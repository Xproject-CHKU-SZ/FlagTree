#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <stdlib.h>
#include <string.h>
static int core,bytes;
static unsigned char data[8192*4],saved[8192*4];
static float out[8192+256];
static int accesses[64][2];
int sim_load_param(int i){assert(i<2);return i;}
int sim_core_id(void){return core;}
void sim_mfence(int i){}
void sim_in(void*dst,void*src,int offset,int n){
 assert(!offset && src==data+core*128*bytes && n==128*bytes);
 memcpy(dst,src,n);accesses[core][0]++;
}
void sim_out(void*dst,void*src,int offset,int n){
 assert(!offset && dst==out+(core+1)*128 && n==512);
 memcpy(dst,src,n);accesses[core][1]++;
}
extern void _full_tile(void*,int,int,int64_t,int64_t,void*,int,int,int64_t,int64_t,int,int,int);
int main(int argc,char**argv){
 int kind=atoi(argv[1]);bytes=kind?2:4;
 for(int i=0;i<8192;i++){
  float f=i%17+1;
  if(!kind)memcpy(data+4*i,&f,4);
  else if(kind==1){_Float16 h=f;memcpy(data+2*i,&h,2);}
  else memcpy(data+2*i,((unsigned char*)&f)+2,2);
 }
 memcpy(saved,data,sizeof(data));
 for(int i=0;i<8192+256;i++)out[i]=-137;
 for(core=0;core<64;core++)_full_tile(data,64,128,128,1,out+128,64,128,128,1,1,1,1);
 for(int i=0;i<64;i++)assert(accesses[i][0]==1 && accesses[i][1]==1);
 assert(!memcmp(saved,data,sizeof(data)));
 for(int i=0;i<8192;i++)assert(out[i+128]==i%17+1);
 for(int i=0;i<128;i++)assert(out[i]==-137 && out[128+8192+i]==-137);
 puts("8192 values, 128+128 guards, unchanged input, 64 single reads and writes");
}
