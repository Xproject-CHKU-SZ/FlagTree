"""Build seven isolated job assets from the pinned F06 v26 runner."""
import hashlib
from pathlib import Path

PARENT = {
    'assess.py': '51259f71b320b38d0d18f2263f058f7c5ecc716729afd59531de7d92cae7b044',
    'model_probe.py': '6f1327b966a08bd011bd99625c4cb5168ac8eedc7bf49b9fac65686c5f5fba7e',
    'segmented_execution.py': 'a79c86e19ee2db03485d156be978c4471613a061893c11f80485f60adb662c3c',
    'task_paths.py': '616583b5e2c9358cf25920dc7bcef6c814bb776f045f661bbc07b4cf0839e891',
    'tensor_entry.py': '35343392d2630d5d699118dd8b1dcf3c908633bdc255e82ffbd346d2cd6f59d7',
}
EXTRA = ('clip_precision.py', 'runtime20.py', 'rope_alias.py')


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Expected one site for ' + old)
    return text.replace(old, new)


def probe(src):
    s = change(src, "        state['fp16_conversion']=adapter.apply_fp16(True)", """        import runtime20
        if runtime20.route(spec['model_name'], manifest['revision']) == runtime20.CLIP:
            clip_master = runtime20.checkpoint_copy(adapter.model, followup_snapshot)
        state['fp16_conversion']=adapter.apply_fp16(True)""")
    s = change(s, '            selected, selected_route = select_segmented(adapter, segment_entries, inputs, validate_model,\n'
                  '                dict(atol=tolerance, rtol=tolerance), state, torch.cuda.synchronize, dynamic=dynamic, **recovery)',
               """            import runtime20
            special = runtime20.route(spec['model_name'], manifest['revision'])
            if special is not None:
                assert raw_device_reference and state['candidate_search_reference']['uncast_reference']
                if special == runtime20.CLIP and a.dtype == 'float16':
                    roots = runtime20.start_mixed(adapter, roots, clip_master, state)
                    state['baseline_parameter_dtypes'] = state['actual_parameter_dtypes']
                    state['actual_parameter_dtypes'] = dict(collections.Counter(
                        str(p.dtype) for root in roots for p in root.parameters()))
                selected, selected_route = runtime20.select(
                    special, adapter, inputs, validate_model, dict(atol=tolerance, rtol=tolerance),
                    state, native_public_output, eager_fp32_public_output)
            else:
                selected, selected_route = select_segmented(adapter, segment_entries, inputs, validate_model,
                    dict(atol=tolerance, rtol=tolerance), state, torch.cuda.synchronize, dynamic=dynamic, **recovery)""")
    return change(s, '            if native_candidates:\n                state[\'candidate_selection_policy\']',
                  """            if special is not None:
                state['candidate_selection_policy'] = special
            elif native_candidates:
                state['candidate_selection_policy']""")


def assess(src):
    s = change(src, " data=dict(__name__='__main__',__file__=str(probe))",
               """ import runtime20
 data=dict(__name__='__main__',__file__=str(probe),followup_snapshot=snap)""")
    s = change(s, ' chosen_policy=policy', """ chosen_policy=policy
 special=runtime20.route(m['model'],m['revision'])
 if special:assert special==policy
 reports={}
 mixed=s.get('clip_storage')
 assert bool(mixed)==(m['index']==3 and m['dtype']=='float16')
 if mixed:
  rec.update(clip_storage=mixed,arithmetic='mixed FP16 projections and FP32 backbone')
  write('clip-storage.json',mixed)
 def store(entry,value):
  if not mixed:return value
  y,reports[entry]=runtime20.public_write(value,data['native_public_output'],data['eager_fp32_public_output'])
  write('clip-prestore.json',reports)
  rec['prestore_sha256']=sha('clip-prestore.json')
  return y""")
    s = change(s, " data['validate_model'](name,y,(),{})",
               " y=store('public',y)\n data['validate_model'](name,y,(),{})")
    s = change(s, " data['validate_model']('task_'+name,bound_y,(),{})",
               " bound_y=store('bound',bound_y)\n data['validate_model']('task_'+name,bound_y,(),{})")
    s = change(s, "   lower=selected_task_backend(seg,ind,s,dict(selection=dict(route=policy)),dict(atol=tol,rtol=tol),towers[entry],m['key']+'-'+entry)",
               """   args=(dict(atol=tol,rtol=tol),towers[entry],m['key']+'-'+entry)
   if special:lower=runtime20.lower(policy,s,args[1],args[2],args[0])
   else:lower=selected_task_backend(seg,ind,s,dict(selection=dict(route=policy)),*args)""")
    start = s.index('   # Give the known length-sensitive adapters')
    end = s.index('   bound[entry]=bind', start)
    s = s[:start] + """   limit=graph_limit(entry,runtime20.budget(m,entry))
""" + s[end:]
    s = change(s, "   setattr(adapter,entry,measured(entry,bound[entry]))",
               """   call=runtime20.task_write(bound[entry]) if mixed else bound[entry]
   setattr(adapter,entry,measured(entry,call))""")
    s = change(s, " phase('full task')", """ if special==runtime20.ROPE:
  write('rope-rewrites.json',s.get('rope_rewrites',{}))
  assert s['rope_rewrites'].get(m['key']+'-forward',0)>0
 phase('full task')""")
    return change(s, "  write('f06-batches.json',", """  if special==runtime20.ROPE:write('rope-rewrites.json',s['rope_rewrites'])
  write('f06-batches.json',""")


def build(parent):
    result = {}
    for name, expected in PARENT.items():
        raw = (Path(parent) / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Unexpected runner parent ' + name)
        result[name] = raw.decode()
    for name in EXTRA:
        result[name] = (Path(__file__).parent / name).read_text()
    result['model_probe.py'] = probe(result['model_probe.py'])
    result['assess.py'] = assess(result['assess.py'])
    result['tensor_entry.py'] = change(result['tensor_entry.py'],
        "    if state.get('model') == 'nomic-ai/nomic-embed-text-v2-moe':",
        """    # Each supplement process owns one model and one task.
    if state.get('model') in ('sentence-transformers/all-mpnet-base-v2',
            'Qwen/Qwen3-Embedding-0.6B', 'intfloat/multilingual-e5-large',
            'BAAI/bge-reranker-v2-m3', 'openai/clip-vit-large-patch14'):""")
    for name, src in result.items():
        compile(src, name, 'exec')
    return result
