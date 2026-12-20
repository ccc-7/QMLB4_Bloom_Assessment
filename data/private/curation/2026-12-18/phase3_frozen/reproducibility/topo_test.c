#include <assert.h>
#define MAXV 8
typedef struct {int numVertices,numEdges;char VerticesList[MAXV];int Edge[MAXV][MAXV];} MGraph;
int uniquely(MGraph G) {
    int degree[MAXV]={0};
    for (int j=0;j<G.numVertices;j++)
        for (int i=0;i<G.numVertices;i++)
            degree[j]+=(G.Edge[i][j]!=0); // count incoming edges
    for (int k=0;k<G.numVertices;k++) {
        int v=-1;
        for (int j=0;j<G.numVertices;j++) if (degree[j]==0) {
            if (v!=-1) return 0; // more than one choice
            v=j;
        }
        if (v==-1) return 0; // cycle or no eligible vertex
        degree[v]=-1; // mark as processed
        for (int j=0;j<G.numVertices;j++) if (G.Edge[v][j]) --degree[j];
    }
    return 1;
}
int main(void){MGraph g={0};g.numVertices=3;g.Edge[0][1]=2;g.Edge[1][2]=7;assert(uniquely(g)==1);g.Edge[1][2]=0;assert(uniquely(g)==0);g.Edge[1][0]=1;assert(uniquely(g)==0);g.numVertices=1;g.Edge[0][1]=0;assert(uniquely(g)==1);return 0;}