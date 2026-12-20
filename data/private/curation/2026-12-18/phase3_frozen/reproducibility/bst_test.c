#include <stdlib.h>
#include <assert.h>
#define MAX_SIZE 32
typedef struct {int SqBiTNode[MAX_SIZE]; int ElemNum;} SqBiTree;
#define false 0
#define true 1
typedef int bool;
bool judgeBST(SqBiTree bt) {
 int k,m,*pmin,*pmax;
 pmin=(int *)malloc(sizeof(int)*(bt.ElemNum));
 pmax=(int *)malloc(sizeof(int)*(bt.ElemNum));
 for(k=0;k<bt.ElemNum;k++) pmin[k]=pmax[k]=bt.SqBiTNode[k];
 for(k=bt.ElemNum-1;k>0;k--) { // move from the last leaf toward root
  if(bt.SqBiTNode[k]!=-1) {
   m=(k-1)/2; // parent
   if(k%2==1 && bt.SqBiTNode[m]>pmax[k]) pmin[m]=pmin[k];
   else if(k%2==0 && bt.SqBiTNode[m]<pmin[k]) pmax[m]=pmax[k];
   else { free(pmin); free(pmax); return false; }
  }
 }
 free(pmin); free(pmax);
 return true;
}
int main(void){SqBiTree t1={{40,25,60,-1,30,-1,80,-1,-1,27},10},t2={{40,50,60,-1,30,-1,-1,-1,-1,-1,35},11},t3={{40},1},t4={{40,20,60,-1,50},5};assert(judgeBST(t1)==1);assert(judgeBST(t2)==0);assert(judgeBST(t3)==1);assert(judgeBST(t4)==0);return 0;}