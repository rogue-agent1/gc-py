#!/usr/bin/env python3
"""Mark-and-sweep garbage collector simulation."""
import sys

class Obj:
    _id=0
    def __init__(self,val=None):
        Obj._id+=1;self.id=Obj._id;self.val=val;self.refs=[];self.marked=False
    def __repr__(self):return f"Obj({self.id}:{self.val})"

class Heap:
    def __init__(self):self.objects=[];self.roots=[]
    def alloc(self,val=None):
        o=Obj(val);self.objects.append(o);return o
    def add_root(self,o):self.roots.append(o)
    def remove_root(self,o):self.roots=[r for r in self.roots if r is not o]
    def mark(self):
        stack=list(self.roots)
        while stack:
            o=stack.pop()
            if not o.marked:o.marked=True;stack.extend(o.refs)
    def sweep(self):
        alive=[];freed=0
        for o in self.objects:
            if o.marked:o.marked=False;alive.append(o)
            else:freed+=1
        self.objects=alive;return freed
    def gc(self):self.mark();return self.sweep()
    def stats(self):return f"objects={len(self.objects)} roots={len(self.roots)}"

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        h=Heap()
        a=h.alloc("a");b=h.alloc("b");c=h.alloc("c");d=h.alloc("d")
        a.refs.append(b);b.refs.append(c)
        h.add_root(a)
        freed=h.gc()
        assert freed==1  # d is garbage
        assert len(h.objects)==3
        h.remove_root(a)
        freed=h.gc()
        assert freed==3  # all garbage now
        assert len(h.objects)==0
        # cycle test
        h2=Heap();x=h2.alloc("x");y=h2.alloc("y")
        x.refs.append(y);y.refs.append(x)
        freed=h2.gc()
        assert freed==2  # cycle with no root = garbage
        print("All tests passed!")
    else:
        h=Heap();a=h.alloc("root");b=h.alloc("child");c=h.alloc("garbage")
        a.refs.append(b);h.add_root(a)
        print(f"Before GC: {h.stats()}")
        freed=h.gc()
        print(f"After GC: {h.stats()}, freed={freed}")
if __name__=="__main__":main()
