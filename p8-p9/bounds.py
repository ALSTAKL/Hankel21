"""Only exact integer comparisons. D is a target to be exhibited by a seed."""
from math import isqrt

TARGET={7:512, 8:2401, 9:8582, 11:273408, 16:2311094272,
        17:12279939072, 23:2385859554836480, 27:11063259546716733440,
        29:668472148627227148288, 31:73063423016960000000000}

def possible(n,z,S,L,D):
    h=n//2
    v=n-z
    B=(S*S-v)//2
    A=n*v-S*S
    W=n*(h*L-B*B)
    if W<0 or not S or S*A**h<D*(2*h)**h:
        return False
    Q=1<<32
    r=isqrt(4*Q*Q*W//(h-1))   # floor(2hQa)
    # The first factor is rounded up. The remaining h-1 smaller
    # factors use a lower bound on a so that each one is also rounded up.
    return (Q*A>r and
            S*(Q*A+(h-1)*(r+1))*(Q*A-r)**(h-1)>=D*(Q*2*h)**h)

def caps(n,z,D):
    """At first failed upper bound all larger L fail by monotonicity
    of the exact real bound. No monotonicity of rounding is assumed."""
    h=n//2
    C=[-1]*(n+1)
    for s in range(1+z,n-z+1,2):
        b=(s*s-n+z)//2
        L=(b*b+h-1)//h
        if not possible(n,z,s,L,D): continue
        while possible(n,z,s,L+1,D): L+=1
        C[s]=L
    return C

def config():
    lines=[]
    for n,D in TARGET.items():
        assert D*D>(n-2)**n  # z >= 2
        if n%2:
            for z in (0,1):
                lines.append(' '.join(map(str,[n,z]+caps(n,z,D))))
    return '\n'.join(lines)+'\n'
if __name__=='__main__': print(config(),end='')
