// Exhaustive small complements. Sweep at integer breakpoints with optional uniform proof.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
using namespace std;
using V=vector<int>;
int minimum,k,L,n,LOW[2],HIGH[2];
int pop(int x){return __builtin_popcount((unsigned)x);}
int masks[12],row[3],pile[3];
int value(int i,int p,int lo){return pop(p&row[i])*LOW[lo]+pop(p&~row[i])*HIGH[lo];}
bool search(int i,int rem,int trim[3]){
    if(i==k)return !rem;
    for(int p=rem;p;p=(p-1)&rem) {
        if(i+1==k && p!=rem)break;
        if(pop(p)<minimum||pop(rem^p)<minimum*(k-1-i))continue;
        int rest=p&row[i]?p^(p&row[i]&-(p&row[i])):p&(p-1);
        if(value(i,rest,0)>2*HIGH[0] || value(i,rest,1)>2*HIGH[1])continue;
        bool ok=true;
        for(int j=0;j<i && ok;j++) for(int l=0;l<=1;l++)
            if(value(i,rest,l)>value(i,pile[j],l)||value(j,trim[j],l)>value(j,p,l))ok=false;
        if(ok){
            pile[i]=p;trim[i]=rest;
            if(search(i+1,rem^p,trim))return true;
        }
    }
    return false;
}
void rec(int depth,int last){
    if(depth<L){
        for(int v=last;v<(1<<k);v++){masks[depth]=v;rec(depth+1,v);}
        return;
    }
    for(int i=0;i<k;i++){
        row[i]=0;
        for(int j=0;j<L;j++)if(masks[j]>>i&1)row[i]|=1<<j;
    }
    int trim[3]={};
    for(int t=0;t<=4;t++){
        n=2*k+t;
        if(n<L)continue;
        minimum=2;
        if(!search(0,(1<<n)-1,trim)){
            minimum=1;
            if(!search(0,(1<<n)-1,trim))minimum=0;
        }
        cout<<k<<' '<<t<<' '<<L;
        for(int j=0;j<L;j++)cout<<' '<<masks[j];
        if(minimum)for(int i=0;i<k;i++)cout<<' '<<pile[i];
        cout<<'\n';
    }
}
int main(){
    for(int a: {0,2,3,4,5,6,7,8}){
        LOW[0]=a==0||a==8?0:1;
        HIGH[0]=LOW[0]?a+1:1;
        LOW[1]=1; HIGH[1]=a?a:2;
        cout<<"# "<<a<<'\n';
        for(k=2;k<=3;k++)for(L=0;L<=2*k+4;L++)rec(0,1);
    }
}
