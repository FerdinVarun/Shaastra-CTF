import base64, re
s = "Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9"
for i in range(10):
    print(i, repr(s))
    try:
        b = base64.b64decode(s, validate=True)
        t = b.decode('utf-8')
        if t == s: break
        s = t
    except Exception as e:
        print('stop', e); break
