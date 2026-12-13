// Look for a single partition on the whole price range, starting with pairs and triples.
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
using namespace std;
int n,z[16],row[5],p[5],trimmed[5],mode;
int countItems(int set){return __builtin_popcount((unsigned)set);}
int price(int i,int set,int low){return countItems(set&~row[i])+low*countItems(set);}
bool dfs(int i,int pool) {
    if(i==5)return !pool;
    int a=countItems(pool), slots=5-i;
    int minimum=mode==0?2:1,maximum=mode==0?3:6;
    if(a<slots*minimum||a>slots*maximum)return false;
    for(int length:{3,2,4,1,5,6}){
        if(length<minimum||length>maximum||a-length<(slots-1)*minimum||a-length>(slots-1)*maximum)continue;
        for(int bundle=pool;bundle;bundle=(bundle-1)&pool){
            if(countItems(bundle)!=length)continue;
            int cheap=bundle&row[i];
            if(!mode&&length==3&&countItems(cheap)<2)continue;
            int cut=cheap?cheap&-cheap:bundle&-bundle;
            int rest=bundle^cut;
            bool ok=true;
            for(int j=0;j<i&&ok;j++)for(int l:{0,1}){
                if(price(i,rest,l)>price(i,p[j],l)||price(j,trimmed[j],l)>price(j,bundle,l))ok=false;
            }
            if(!ok)continue;
            p[i]=bundle;trimmed[i]=rest;
            if(dfs(i+1,pool^bundle))return true;
        }
    }
    return false;
}
int main(){
    string header;getline(cin,header);
    while(cin>>n){
        fill(row,row+5,0);
        for(int j=0;j<n;j++){
            cin>>z[j];
            for(int i=0;i<5;i++)if(z[j]>>i&1)row[i]|=1<<j;
        }
        for(mode=0;mode<2;mode++)if(dfs(0,(1<<n)-1))break;
        if(mode==2){
            for(int j=0;j<n;j++)cerr<<z[j]<<' ';
            cerr<<'\n';return 1;
        }
        for(int j=0;j<n;j++)cout<<z[j]<<' ';
        for(int i=0;i<5;i++)cout<<p[i]<<(i==4?'\n':' ');
    }
}
