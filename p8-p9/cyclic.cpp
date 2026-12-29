// Read conservative upper bounds for L from bounds.py. For z=1 fix the
// zero at position 0 by rotation. Fix the next available sign to +1.
#include <iostream>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
using namespace std;
using U=uint64_t;
int main() {
    int n,z,cap[32];
    ios::sync_with_stdio(false);
    while(cin>>n>>z) {
        assert(n%2==1 && n<=31 && n>=5 && (z==0 || z==1));
        for(int i=0;i<=n;i++) cin>>cap[i];
        int h=n/2;
        if(*max_element(cap,cap+n+1)<h) continue;
        U mask=(U(1)<<n)-1;
        for(U w=0;w<=mask;w+=2<<z) {
            int s=abs(n-z-2*__builtin_popcountll(w));
            int remaining=cap[s]-h; // each squared correlation is at least 1
            if(remaining<0) continue;
            U a=w|(w<<n);
            for(int j=1;j<=h;++j) {
                U use=z ? (mask-1-(U(1)<<j)) : mask;
                int r=n-2*z-2*__builtin_popcountll((w^(a>>(n-j)))&use);
                remaining-=r*r-1;
                if(remaining<0) break;
            }
            if(remaining>=0) cout<<n<<' '<<z<<' '<<w<<'\n';
        }
    }
}
