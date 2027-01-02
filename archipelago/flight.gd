extends RefCounted

# State [x,y,z,vx,vy,vz] in scalar doubles. Local -Z points out to sea.
const H = 1.0 / 120.0
var wind := 0.0
var drag := 0.019
var mass := 1.0
var gravity := 9.81
var linear := false

func slope(q: PackedFloat64Array, control: Vector3) -> PackedFloat64Array:
	var x := q[3] - wind
	var y := q[4]
	var z := q[5]
	var k := drag / mass
	if not linear:
		k *= sqrt(x*x + y*y + z*z)
	return PackedFloat64Array([q[3],q[4],q[5],control.x-k*x,control.y-gravity-k*y,control.z-k*z])

func add(q: PackedFloat64Array, k: PackedFloat64Array, dt: float) -> PackedFloat64Array:
	var out := q.duplicate()
	for i in 6:
		out[i] += k[i] * dt
	return out

func step(q: PackedFloat64Array, control := Vector3.ZERO, h := H, method := "RK4") -> PackedFloat64Array:
	var a := slope(q,control)
	if method == "Euler":
		return add(q,a,h)
	var b := slope(add(q,a,h/2),control)
	if method == "Midpoint":
		return add(q,b,h)
	var out := q.duplicate()
	if method == "Heun":
		var end := slope(add(q,a,h),control)
		for i in 6:
			out[i] += h*(a[i]+end[i])/2
		return out
	assert(method == "RK4")
	var c := slope(add(q,b,h/2),control)
	var d := slope(add(q,c,h),control)
	for i in 6:
		out[i] += h*(a[i]+2*b[i]+2*c[i]+d[i])/6
	return out

static func point(q: PackedFloat64Array) -> Vector3:
	return Vector3(q[0],q[1],q[2])

static func wave(x: float,z: float,t: float) -> float:
	return 0.28*sin(0.19*x+0.13*z+1.6*t)+0.12*sin(0.37*z-1.9*t)

static func deck(t: float,rate:=.19) -> Vector3:
	var x := 11.0*sin(t*rate)
	return Vector3(x,1.8+wave(x,-54,t),-54)

static func relative(p: Vector3,t: float,rate:=.19) -> Vector3:
	var attitude := Basis.from_euler(Vector3(.025*cos(t*1.9),0,.04*sin(t*1.6)))
	return attitude.transposed()*(p-Vector3.UP*.475-deck(t,rate))

static func clearance(p: Vector3,t: float,rate:=.19) -> float:
	return relative(p,t,rate).y

static func crossing(a: Vector3,b: Vector3,t: float,h: float,rate:=.19) -> float:
	assert(clearance(a,t,rate)>=0 and clearance(b,t+h,rate)<=0)
	var lo := 0.0
	var hi := 1.0
	while (hi-lo)*h > 0.000001:
		var mid := (lo+hi)*.5
		if clearance(a.lerp(b,mid),t+h*mid,rate)>0:
			lo = mid
		else:
			hi = mid
	return (lo+hi)*.5
