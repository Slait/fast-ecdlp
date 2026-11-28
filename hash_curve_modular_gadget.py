#!/usr/bin/env python3
"""Reference checks for secp256k1 modular-residue curve membership gadget."""
import json
P=int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F",16)

def witness(x,y,p):
    q2,u=divmod(x*x,p)
    q3,r3=divmod(u*x,p)
    qy,ry=divmod(y*y,p)
    diff=r3+7-ry
    if diff%p or diff//p not in (0,1): return None
    q4=diff//p
    return (q2,u,q3,r3,qy,ry,q4,p-1-u,p-1-r3,p-1-ry)

def check(p):
    on=off=0
    for x in range(p):
        for y in range(p):
            w=witness(x,y,p)
            curve=((y*y-(x*x*x+7))%p)==0
            assert (w is not None)==curve
            if w:
                q2,u,q3,r3,qy,ry,q4,su,s3,sy=w
                assert x*x==p*q2+u and u*x==p*q3+r3 and y*y==p*qy+ry
                assert r3+7==ry+p*q4 and q4 in (0,1)
                assert u+su+1==p and r3+s3+1==p and ry+sy+1==p
                assert all(0<=z<p for z in (q2,u,q3,r3,qy,ry))
                on+=1
            else: off+=1
    return {"p":p,"on_curve_pairs":on,"off_curve_pairs":off}

def main():
    O=2*P; N=4*P+1; cOp=O*P; W=513
    assert cOp<2**W and N<2**W
    assert 2*P<=O and O+2*P<N
    print(json.dumps({
        "small_field_checks":[check(p) for p in (11,13,17,101)],
        "secp256k1_p_bits":P.bit_length(),"O":O,"N":N,
        "cOp":cOp,"slot_width_bits":W,
        "m24":{"forms":2825,"source_slots":4224},
        "status":"arithmetic PASS; Lean integration OPEN"
    },indent=2))

if __name__=="__main__": main()
