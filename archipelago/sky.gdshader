shader_type sky;
float hash(vec2 p) {return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){
	vec2 i=floor(p),f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
void sky(){
	float h=max(0.,EYEDIR.y);
	vec3 blue=mix(vec3(.46,.76,1.1),vec3(.055,.29,.6),sqrt(h));
	vec2 p=EYEDIR.xz*2./(.13+h);
	float n=noise(p)*.54+noise(p*2.3)*.28+noise(p*5.)*.12+noise(p*11.)*.06;
	COLOR=mix(blue,vec3(1.3,1.28,1.22),smoothstep(.44,.72,n)*smoothstep(.002,.09,h));
}
