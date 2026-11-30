"""Reversible string pooling for the fixed private snapshot; no field removal."""
import base64,bz2,hashlib,json

CODEC='salus-source-hold-string-pool-v1'
MAX_DEPTH=64
MAX_NODES=2_000_000

def require(ok,code='ENVELOPE_SCOPE'):
    if not ok:raise ValueError(code)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def pack(value,limit):
    raw=canonical(value);require(len(raw)<=limit,'PLAINTEXT_BOUND')
    strings=[];index={};containers=[];container_index={};nodes=0
    def string_id(v):
        if v not in index:index[v]=len(strings);strings.append(v)
        return index[v]
    def shared(v):
        raw_node=canonical(v)
        if len(raw_node)<128:return v
        digest=hashlib.sha256(raw_node).digest()
        for i in container_index.get(digest,[]):
            if containers[i]==v:return [-1,i]
        i=len(containers);containers.append(v);container_index.setdefault(digest,[]).append(i)
        return [-1,i]
    def visit(v,depth=0):
        nonlocal nodes
        nodes+=1;require(depth<=MAX_DEPTH and nodes<=MAX_NODES,'PLAINTEXT_BOUND')
        if isinstance(v,str):
            return [string_id(v)]
        if isinstance(v,dict):
            require(all(type(k)is str for k in v),'PLAINTEXT_BOUND')
            return shared([-2,*[[string_id(k),visit(x,depth+1)]for k,x in v.items()]])
        if isinstance(v,(list,tuple)):return shared([None,*[visit(x,depth+1)for x in v]])
        require(v is None or type(v)in (bool,int,float),'PLAINTEXT_BOUND');return v
    tree=visit(value)
    return {'codec':CODEC,'original_sha256':hashlib.sha256(raw).hexdigest(),'original_bytes':len(raw),'strings':strings,'containers':containers,'tree':tree}

def unpack(packed,limit):
    require(type(packed)is dict and set(packed)=={'codec','original_sha256','original_bytes','strings','containers','tree'})
    require(packed['codec']==CODEC and type(packed['original_bytes'])is int and 0<=packed['original_bytes']<=limit)
    pool=packed['strings'];require(type(pool)is list and len(pool)<=MAX_NODES and all(type(x)is str for x in pool))
    containers=packed['containers'];require(type(containers)is list and len(containers)<=MAX_NODES)
    require(sum(len(x.encode())for x in pool)<=limit,'DECOMPRESSION_BOUND')
    nodes=0;expanded_bytes=0
    def charge(size):
        nonlocal expanded_bytes
        expanded_bytes+=size;require(expanded_bytes<=limit,'DECOMPRESSION_BOUND')
    def visit(v,depth=0,ceiling=None):
        nonlocal nodes
        require(depth<=MAX_DEPTH,'DECOMPRESSION_BOUND')
        if isinstance(v,list)and len(v)==2 and type(v[0])is int and v[0]==-1 and type(v[1])is int:
            bound=len(containers)if ceiling is None else ceiling
            require(0<=v[1]<bound)
            return visit(containers[v[1]],depth,v[1])
        nodes+=1;require(depth<=MAX_DEPTH and nodes<=MAX_NODES,'DECOMPRESSION_BOUND')
        require(not isinstance(v,dict))
        if isinstance(v,list):
            if len(v)>=1 and type(v[0])is int and v[0]==-2:
                result={};charge(2+max(0,len(v)-2))
                for row in v[1:]:
                    require(type(row)is list and len(row)==2 and type(row[0])is int and 0<=row[0]<len(pool))
                    key=pool[row[0]];require(key not in result);charge(len(canonical(key))+1)
                    result[key]=visit(row[1],depth+1,ceiling)
                return result
            if len(v)==1 and type(v[0])is int:
                require(0<=v[0]<len(pool));s=pool[v[0]];charge(len(canonical(s)));return s
            require(len(v)>=1 and v[0]is None)
            charge(2+max(0,len(v)-2))
            return [visit(x,depth+1,ceiling)for x in v[1:]]
        require(v is None or type(v)in (bool,int,float));charge(len(canonical(v)));return v
    value=visit(packed['tree']);raw=canonical(value)
    require(len(raw)<=limit,'DECOMPRESSION_BOUND')
    require(len(raw)==expanded_bytes==packed['original_bytes'] and hashlib.sha256(raw).hexdigest()==packed['original_sha256'])
    return value

class PackedManifest:
    def __init__(self,original):self.original=original
    def __getattr__(self,key):return getattr(self.original,key)
    def seal(self,payload,public_key,binding):
        require(type(payload)is dict and payload.get('schema')==1 and payload.get('binding')==binding)
        packed=pack(payload,self.original.MAX_PLAINTEXT)
        # Prove exact canonical identity before encryption, not merely codec success.
        require(canonical(unpack(packed,self.original.MAX_PLAINTEXT))==canonical(payload))
        return self.original.seal(pack_transport(packed,self.original.MAX_PLAINTEXT),public_key,binding)

def pack_transport(packed,limit):
    raw=canonical(packed);require(len(raw)<=limit,'PLAINTEXT_BOUND')
    return {'codec':'salus-source-hold-bzip2-pool-v1','packed_bytes':len(raw),
            'packed_sha256':hashlib.sha256(raw).hexdigest(),
            'data':base64.b64encode(bz2.compress(raw,compresslevel=9)).decode()}

def open_transport(box,limit):
    require(type(box)is dict and set(box)=={'codec','packed_bytes','packed_sha256','data'})
    require(box['codec']=='salus-source-hold-bzip2-pool-v1' and type(box['packed_bytes'])is int and 0<=box['packed_bytes']<=limit)
    require(type(box['data'])is str and len(box['data'])<=limit,'DECOMPRESSION_BOUND')
    try:
        compressed=base64.b64decode(box['data'],validate=True);decoder=bz2.BZ2Decompressor()
        raw=decoder.decompress(compressed,max_length=box['packed_bytes']+1)
    except (ValueError,OSError,EOFError):raise ValueError('ENVELOPE_SCOPE')from None
    require(decoder.eof and not decoder.unused_data and len(raw)==box['packed_bytes'],'DECOMPRESSION_BOUND')
    require(hashlib.sha256(raw).hexdigest()==box['packed_sha256'])
    return json.loads(raw)

def open_envelope(envelope,private_key,binding,original):
    value=unpack(open_transport(original.open_envelope(envelope,private_key,binding),original.MAX_PLAINTEXT),original.MAX_PLAINTEXT)
    require(type(value)is dict and value.get('schema')==1 and value.get('binding')==binding)
    return value
