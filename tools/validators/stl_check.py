
# Verificador simple de STL binario: comprueba cabecera y múltiplos de 50 bytes por triángulo
def validate_binary_stl(path:str)->dict:
    with open(path,'rb') as f:
        data=f.read()
    if len(data)<84: return {'ok':False,'msg':'too small'}
    tri_count=int.from_bytes(data[80:84], 'little', signed=False)
    expect=84+tri_count*50
    return {'ok': len(data)==expect, 'triangles': tri_count, 'size': len(data), 'expected': expect}
