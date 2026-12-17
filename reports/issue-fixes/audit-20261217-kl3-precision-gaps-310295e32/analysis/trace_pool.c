// CPU-only replay of scalar LLVM. One program/core at a time. No device calls.
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#define L 6144
#define GUARD 256
static int pid,core,grid,n,block,size;
static long long masks[20*32];
static uint32_t data[L*32+1024];
static float top[L+2*GUARD],bottom[L+2*GUARD];
static int writes[2][L+2*GUARD],outside,maskbytes,first[4],readcount;
extern void _pool2(void*,void*,void*,void*,int,int,int);
int sim_load_param(int k){assert(k>=0&&k<=2);return k==2?64:(k?grid:pid);}
int sim_core_id(void){return core;}
void sim_mfence(int k){}
void sim_sync(int k){}
static int in(const void *p,const void *buf,size_t sz,int len) {
  return (uintptr_t)p>=(uintptr_t)buf && (uintptr_t)p+len<=(uintptr_t)buf+sz;
}
void sim_in(void* dst,void* src,int offset,int len) {
  assert(!offset && len>=0 && len<=512);
  if(in(src,masks,sizeof(masks),len)){
    int start=(int)((long long*)src-masks);
    if((start*8+len)>16*n*8)outside++;
    if(!pid&&!core&&readcount<4)first[readcount++]=start;
    maskbytes+=len;
  }else assert(in(src,data,sizeof(data),len));
  memcpy(dst,src,len);
}
void sim_out(void* dst,void* src,int offset,int len) {
  assert(!offset && len>=0 && len%4==0 && len<=512);
  int j=in(dst,top,sizeof(top),len)?0:1;
  float *start=j?bottom:top;
  assert(in(dst,start,sizeof(top),len));
  for(int i=0;i<len/4;i++)writes[j][(float*)dst-start+i]++;
  memcpy(dst,src,len);
}
int main(int argc,char**argv) {
  n=atoi(argv[1]);block=atoi(argv[2]);int ty=atoi(argv[3]);
  size=ty?2:4;grid=L/block;
  for(int i=0;i<16*n;i++)masks[i]=i%n<1+(i/n*5)%(n-1);
  for(int i=16*n;i<20*32;i++)masks[i]=7;
  for(int i=0;i<L*n;i++) {
    float x=i%19+1;
    if(ty==0)memcpy((char*)data+4*i,&x,4);
    else if(ty==1){_Float16 y=x;memcpy((char*)data+2*i,&y,2);}
    else {uint32_t tmp;memcpy(&tmp,&x,4);uint16_t y=tmp>>16;memcpy((char*)data+2*i,&y,2);}
  }
  for(int i=0;i<L+2*GUARD;i++)top[i]=bottom[i]=-173;
  for(pid=0;pid<grid;pid++)for(core=0;core<64;core++)_pool2(data,masks,top+GUARD,bottom+GUARD,grid,1,1);
  int bad=0,wrong=0,dirty=0,even=0,odd=0,miss=0;
  for(int i=0;i<L;i++){
    int a=0,b=0;
    for(int j=0;j<n;j++){
      int m=masks[i/384*n+j];a+=m*((i/384*384*n+j*384+i%384)%19+1);b+=m;
    }
    bad+=top[GUARD+i]!=a;
    int err=bottom[GUARD+i]!=b; wrong+=err;
    if(i%2)odd+=err;else even+=err;
    for(int o=0;o<2;o++)miss+=writes[o][GUARD+i]!=1;
  }
  for(int i=0;i<L+2*GUARD;i++)if(i<GUARD||i>=GUARD+L)
      dirty+=top[i]!=-173 || bottom[i]!=-173 || writes[0][i] || writes[1][i];
  printf("{\"numerator_bad\":%d,\"count_bad\":%d,\"even_bad\":%d,\"odd_bad\":%d,\"output_guard\":%d,\"mask_tail_reads\":%d,\"output_write_count_error\":%d,\"mask_read_offsets\":[",bad,wrong,even,odd,dirty,outside,miss);
  for(int i=0;i<readcount;i++)printf("%s%d",i?",":"",first[i]);
  printf("]}\n");
  return 0;
}
