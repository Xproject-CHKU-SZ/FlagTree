"""EVIE 在 MLU 上的固定视觉网格专化。

保留原视觉权重、文本权重、投影和逐 token 输出；视觉位置、attention 分段及
M-RoPE 位置作为固定合同预计算。每次调用原生、回读或编译入口前都必须调用
FixedEvie.validate_inputs。该校验明确在导出图之外执行，不能省略，也不能
将此固定网格适配表述为通用视觉动态 Shape 支持。
"""
import types
import torch
from transformers.modeling_outputs import BaseModelOutputWithPooling

def _attention(self,hidden_states,cu_seqlens,position_embeddings=None,max_seqlen=None,**kwargs):
    import transformers.models.qwen3_5.modeling_qwen3_5 as q
    n=hidden_states.shape[0]
    query,key,value=self.qkv(hidden_states).reshape(n,3,self.num_heads,-1).permute(1,0,2,3).unbind(0)
    query,key=q.apply_rotary_pos_emb_vision(query,key,*position_embeddings)
    query,key,value=(t.transpose(0,1).unsqueeze(0) for t in (query,key,value))
    interface=q.ALL_ATTENTION_FUNCTIONS.get_interface(self.config._attn_implementation,q.eager_attention_forward)
    pieces=[torch.split(t,self._export_lengths,dim=2) for t in (query,key,value)]
    outputs=[interface(self,a,b,c,attention_mask=None,scaling=self.scaling,dropout=0.0,is_causal=False,**kwargs)[0] for a,b,c in zip(*pieces)]
    return self.proj(torch.cat(outputs,dim=1).reshape(n,-1).contiguous())

def _vision(self,hidden_states,grid_thw,**kwargs):
    hidden_states=self.patch_embed(hidden_states)
    pos=(self.pos_embed(self._export_interp_indices)*self._export_interp_weights[:,:,None]).sum(1)
    hidden_states=hidden_states+pos.to(hidden_states.dtype)
    positions=self.rotary_pos_emb(hidden_states,self._export_position_ids)
    hidden_states=hidden_states.reshape(hidden_states.shape[0],-1)
    for block in self.blocks:
        hidden_states=block(hidden_states,cu_seqlens=self._export_cu,max_seqlen=self._export_max_seqlen,position_embeddings=positions)
    return BaseModelOutputWithPooling(last_hidden_state=hidden_states,pooler_output=self.merger(hidden_states))

def _image_features(self,pixel_values,image_grid_thw=None,**kwargs):
    result=self.visual(pixel_values.type(self.visual.dtype),grid_thw=image_grid_thw)
    return BaseModelOutputWithPooling(last_hidden_state=result.last_hidden_state,
                                     pooler_output=torch.split(result.pooler_output,self._export_image_sizes))

def _fixed_placeholder_mask(self,input_ids,inputs_embeds,image_features=None,video_features=None):
    # Value-dependent checks run in FixedEvie.validate_inputs before every invocation.
    if input_ids is None or video_features is not None:
        raise ValueError('Fixed image specialization requires input IDs and no video')
    image=(input_ids==self.config.image_token_id).unsqueeze(-1).to(inputs_embeds.device)
    video=(input_ids==self.config.video_token_id).unsqueeze(-1).to(inputs_embeds.device)
    return image,video

def specialize_evie(encoder,features):
    """Prepare exact constants from this validated input contract outside exported execution."""
    import transformers.models.qwen3_5.modeling_qwen3_5 as q
    base=encoder[0].auto_model;vision=base.visual;grid=features['image_grid_thw'].to('mlu')
    if q.is_flash_attention_requested(vision.config):raise ValueError('Candidate requires original eager/SDPA vision attention')
    index,weight=q.get_vision_interpolation_indices_and_weights(grid,num_grid_per_side=vision.num_grid_per_side,
        mode=vision.interpolation_mode,align_corners=vision.interpolation_align_corners,spatial_merge_size=vision.spatial_merge_size)
    position=q.get_vision_position_ids(grid,vision.spatial_merge_size)
    cu,maxlen=q.get_vision_attention_seqlens(grid,vision.config)
    lengths=tuple(int(x) for x in (cu[1:]-cu[:-1]).cpu().tolist())
    maxlen=max(lengths) if maxlen is None else int(maxlen)
    for name,value in [('interp_indices',index),('interp_weights',weight),('position_ids',position),('cu',cu)]:
        vision.register_buffer('_export_'+name,value)
    vision._export_max_seqlen=int(maxlen)
    for block in vision.blocks:
        block.attn._export_lengths=lengths;block.attn.forward=types.MethodType(_attention,block.attn)
    vision.forward=types.MethodType(_vision,vision)
    base._export_image_sizes=tuple(int(x) for x in (grid.prod(-1)//vision.spatial_merge_size**2).cpu().tolist())
    base.get_image_features=types.MethodType(_image_features,base)
    base.get_placeholder_mask=types.MethodType(_fixed_placeholder_mask,base)
    positions,deltas=base.get_rope_index(features['input_ids'].to('mlu'),mm_token_type_ids=features['mm_token_type_ids'].to('mlu'),image_grid_thw=grid,attention_mask=features['attention_mask'].to('mlu'))
    base.register_buffer('_export_text_positions',positions)
    base.register_buffer('_export_rope_deltas',deltas)
    return {'grid_thw':grid.cpu().tolist(),'segments':list(lengths),'max_seqlen':int(maxlen),
            'image_sizes':list(base._export_image_sizes),'scope':'fixed grid, batch, token positions; no general visual dynamic-shape claim'}

class FixedEvie(torch.nn.Module):
    def __init__(self,encoder,keys,features):
        super().__init__();self.encoder=encoder;self.keys=keys
        self._shapes={k:tuple(features[k].shape) for k in keys}
        self._dtypes={k:features[k].dtype for k in keys}
        for key in ['image_grid_thw','attention_mask','mm_token_type_ids']:
            self.register_buffer('_contract_'+key,features[key].detach().clone().to('mlu'))
        config=encoder[0].auto_model.config
        self.register_buffer('_contract_image_mask',(features['input_ids']==config.image_token_id).to('mlu'))
        self.register_buffer('_contract_video_mask',(features['input_ids']==config.video_token_id).to('mlu'))

    def validate_inputs(self,*values):
        if len(values)!=len(self.keys):raise ValueError('Fixed visual input arity changed')
        data=dict(zip(self.keys,values));config=self.encoder[0].auto_model.config
        for key,value in data.items():
            if tuple(value.shape)!=self._shapes[key] or value.dtype!=self._dtypes[key]:
                raise ValueError('Fixed visual shape/dtype mismatch: '+key)
        for key in ['image_grid_thw','attention_mask','mm_token_type_ids']:
            if not torch.equal(data[key],getattr(self,'_contract_'+key)):
                raise ValueError('Fixed visual value contract mismatch: '+key)
        for name,token in [('image',config.image_token_id),('video',config.video_token_id)]:
            if not torch.equal(data['input_ids']==token,getattr(self,'_contract_'+name+'_mask')):
                raise ValueError('Fixed visual placeholder positions mismatch: '+name)
        return True
    def forward(self,*values):
        data={key:value for key,value in zip(self.keys,values)}
        data.update(modality='message',use_cache=False,position_ids=self.encoder[0].auto_model._export_text_positions)
        return self.encoder(data)['token_embeddings'].float()
