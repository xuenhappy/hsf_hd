"""Appendix C. Python 3, standard library only. All cases are constructed, not observations."""
from math import exp,log,sinh
from itertools import product
import json
def require(test,case):
    if not test: raise ArithmeticError(case)
def rk(y,t,h,f):
    def add(y,k,d):return tuple(a+d*b for a,b in zip(y,k))
    a=f(t,*y)
    b=f(t+h/2,*add(y,a,h/2))
    c=f(t+h/2,*add(y,b,h/2))
    d=f(t+h,*add(y,c,h))
    return tuple(w+h*(i+2*j+2*k+l)/6 for w,i,j,k,l in zip(y,a,b,c,d))
def slider():
    records=[]
    for loss in (0,1):
        for n in (16,32,64):
            y=(0,2,0,0)
            er=bal=0
            for i in range(2*n+1):
                t=i/n
                q,v,U,Q=y
                e=exp(-t)
                th=4*(e-e*e) if loss else 2*(1-e*e)
                target=(2*(1-e),2*e,th,2*(1-e*e)-th)
                er=max(er,*(abs(a-b)for a,b in zip(y,target)))
                bal=max(bal,abs(v*v/2+U+Q-2))
                if i<2*n:y=rk(y,t,1/n,lambda t,q,v,U,Q:(v,-v,v*v-loss*U,loss*U))
            records.append([loss,n,er,bal,y])
            if n==64:require(max(er,bal)<1e-7,'C.1')
    return records
def edges():
    tc=2*log(2)
    def H(g):return 6.75-2*g+(g*g+(1-g)**2)/2
    def path(t):return 1.5-exp(-min(t,tc)/2)
    table=[]
    for t in (0,.5,1,tc,2):
        a=path(t)
        diff=H(a)-H(.5)
        require(abs(diff-(exp(-min(t,tc))-1))<1e-12,'C.2 potential')
        table.append([t,a,1-a,2*a-1,diff])
    errors=[]
    for n in (16,32,64):
        g=.5;err=0
        for j in range(2*n):
            g=min(1,rk((g,),j/n,1/n,lambda t,g:(.75-g/2,))[0])
            err=max(err,abs(g-path((j+1)/n)))
        errors.append([n,err])
    require(errors[-1][1]<1e-8,'C.2 path')
    return dict(table=table,errors=errors,windows=[2*log((2*path(1)-1)/d)for d in (.2,.22)])
def field():
    records=[]
    for n in (4,8,16,32):
        t=.5
        u=[(1+t)*(j/n)**2 for j in range(n+1)]
        v=[(j/n)**2 for j in range(n+1)]
        grad=[n*(b-a) for a,b in zip(u,u[1:])]
        H=sum(g*g for g in grad)/(2*n)
        rate=sum(g*(b-a)for g,a,b in zip(grad,v,v[1:]))
        bd=grad[-1]*v[-1]-grad[0]*v[0]
        interior=sum((grad[j-1]-grad[j])*v[j]for j in range(1,n))
        require(abs(rate-bd-interior)<1e-12 and abs(rate-(2-.5/n**2))<1e-12,'C.3')
        records.append([n,H,rate,bd,interior])
    return records
def hidden():
    rows=[]
    for init in (1,-1):
        for n in (16,32,64):
            state=(0,init);reduced=(0,0);err=0
            for j in range(2*n+1):
                t=j/n
                truth=init*exp(-2*t)*sinh(t)
                err=max(err,abs(truth-state[0]),abs(reduced[0]-truth),abs(state[0]-reduced[0]))
                if j==2*n:break
                state=rk(state,t,1/n,lambda t,x,h:(-2*x+h,x-2*h))
                reduced=rk(reduced,t,1/n,lambda t,x,w:(-2*x+init*exp(-2*t)+w,x-2*w))
            if n==64:require(err<1e-7,'C.4')
            rows.append([init,n,err,state[0],reduced[0]])
    return rows
def feedback():
    results={}
    for name,read in [('live',lambda a,b:b),('replay',lambda a,b:a),('off',lambda a,b:0)]:
        rows=[]
        for a,b in product((-1,1),repeat=2):
            u=-read(a,b);r=b+u
            rows.append([a,b,u,r,r*r])
        results[name]=rows
    mse=[sum(row[-1] for row in g)/4 for g in results.values()]
    require(mse==[0,2,1],'C.5')
    results['mse']=mse
    return results
def threshold():
    counts=[0,0,0,0];mistakes=[];first=[0]*4
    def decode(x):
        y=0
        for i in range(3,-1,-1):y=2*y+((x>>i)&1)
        return y
    for a,b in product(range(16),repeat=2):
        for s in range(16):
            y=int(min(a,b)>=s)
            raw=int(min(decode(a),decode(b))>=s)
            edge=int((a>=s)and(b>=s))
            counts[0]+=1;counts[1]+=y
            if y!=raw or y!=edge:mistakes.append([a,b,s])
        for j in range(1,5):
            w=2**(4-j)
            low=min((a//w)*w,(b//w)*w)
            if low>=5 or low+w-1<5:
                require((low>=5)==(min(a,b)>=5),'C.6 prefix')
                first[j-1]+=1
                break
        old=min(a,b)>=5;new=min(a,b)>=8
        counts[2]+=int(old!=new)
        counts[3]+=int(((a>=5)and(b>=8))!=new)
    require(not mistakes and counts==[4096,1496,57,24],'C.6')
    require(first==[64,112,36,44],"C.6 stopping")
    return dict(first=first,counts=counts,rounds=[[n,4*n,4+n] for n in range(1,6)])
if __name__=='__main__':
    print(json.dumps({'C.'+str(i):fn()for i,fn in enumerate(
        (slider,edges,field,hidden,feedback,threshold),1)},indent=2))
