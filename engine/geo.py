"""Geometri yardımcıları: senaryo dosyalarında doğru koordinat üretmek için.
Ekran koordinatı: x sağa, y aşağı. Diyagram alanı 1000x760 piksel (sol üst 0,0)."""
import math

def P(x, y): return (float(x), float(y))
def add(a, b): return (a[0]+b[0], a[1]+b[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def mul(a, k): return (a[0]*k, a[1]*k)
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def lerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def unit(v):
    n = math.hypot(*v); return (v[0]/n, v[1]/n)

def angle_at(V, A, B):
    """V köşesindeki AVB açısı (derece)."""
    a, b = unit(sub(A, V)), unit(sub(B, V))
    return math.degrees(math.acos(max(-1, min(1, a[0]*b[0]+a[1]*b[1]))))

def triangle_from_angles(B_ang, C_ang, base=640, origin=(180, 560)):
    """Taban BC yatay, B solda. B ve C açıları derece. A yukarıda. (A,B,C) döner."""
    B = P(*origin); C = P(origin[0]+base, origin[1])
    A_ang = 180 - B_ang - C_ang
    AB = base * math.sin(math.radians(C_ang)) / math.sin(math.radians(A_ang))
    A = (B[0] + AB*math.cos(math.radians(B_ang)), B[1] - AB*math.sin(math.radians(B_ang)))
    return A, B, C

def fit(points, box=(60, 40, 940, 720)):
    """Nokta sözlüğünü kutuya ortalayarak ölçekler (oranlar korunur)."""
    xs = [p[0] for p in points.values()]; ys = [p[1] for p in points.values()]
    w, h = max(xs)-min(xs), max(ys)-min(ys)
    k = min((box[2]-box[0])/max(w, 1), (box[3]-box[1])/max(h, 1))
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    bx, by = (box[0]+box[2])/2, (box[1]+box[3])/2
    return {n: ((p[0]-cx)*k+bx, (p[1]-cy)*k+by) for n, p in points.items()}

def incenter(A, B, C):
    a, b, c = dist(B, C), dist(A, C), dist(A, B); s = a+b+c
    return ((a*A[0]+b*B[0]+c*C[0])/s, (a*A[1]+b*B[1]+c*C[1])/s)

def bisector_foot(V, A, B):
    """V'den çizilen iç açıortayın AB kenarını kestiği nokta."""
    da, db = dist(V, A), dist(V, B)
    return lerp(A, B, da/(da+db))

def foot(Pt, A, B):
    """Pt'den AB doğrusuna dikme ayağı."""
    d = sub(B, A); t = ((Pt[0]-A[0])*d[0]+(Pt[1]-A[1])*d[1])/(d[0]**2+d[1]**2)
    return add(A, mul(d, t))

def extend(A, B, k):
    """A'dan B'ye giden doğrultuda B'nin ötesine |AB|*k kadar uzatılmış nokta."""
    return add(B, mul(sub(B, A), k))

def midpoint(A, B): return lerp(A, B, 0.5)

def circumcenter(A, B, C):
    ax, ay = A; bx, by = B; cx, cy = C
    d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return (ux, uy)

def on_circle(O, r, deg):
    """Matematiksel açı (derece, saat yönü tersine, 0=sağ) ile çember üzerindeki nokta."""
    return (O[0]+r*math.cos(math.radians(deg)), O[1]-r*math.sin(math.radians(deg)))
