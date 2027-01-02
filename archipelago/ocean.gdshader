shader_type spatial;
uniform float seconds;
uniform bool detail;
varying vec2 sea;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
varying float crest;
varying vec2 slope;
void vertex(){
	vec2 edge=max(abs(VERTEX.xz)-vec2(100.),vec2(0.));
	VERTEX.xz+=sign(VERTEX.xz)*edge*edge*5.;
	sea=VERTEX.xz;
	float a=0.19*VERTEX.x+0.13*VERTEX.z+1.6*seconds;
	float b=0.37*VERTEX.z-1.9*seconds;
	crest=0.28*sin(a)+0.12*sin(b);
	float attenuation=1.-smoothstep(85.,125.,length(VERTEX.xz));
	VERTEX.y+=crest*attenuation;
	slope=vec2(0.0532*cos(a),0.0364*cos(a)+0.0444*cos(b));
	NORMAL=normalize(vec3(-slope.x*attenuation,1.,-slope.y*attenuation));
}
void fragment(){
	float d=texture(depth_tex,SCREEN_UV).r;
	vec4 p=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,mix(CLIP_SPACE_FAR,1.,d),1.);
	float depth=max(0.,VERTEX.z-p.z/p.w);
	float close_up=1.-smoothstep(65.,250.,length(sea));
	vec2 uv=sea+seconds*vec2(.57,-.29);
	float ripple=sin(2.8*uv.x+sin(uv.y*2.1))+sin(3.7*uv.y+uv.x);
	if(detail){
		ripple+=.44*sin(9.7*uv.y+sin(uv.x*4.5)+seconds*2.);
		NORMAL=normalize(NORMAL+vec3(.042*ripple,.035*cos(uv.x*5.+uv.y*6.),0.)*close_up);
	}
	float f=pow(1.-max(0.,dot(NORMAL,VIEW)),4.);
	vec3 water=mix(vec3(.016,.42,.37),vec3(.005,.105,.23),smoothstep(0.,5.,depth));
	ALBEDO=mix(water,vec3(.46,.79,.87),.46*f);
	ALBEDO+=vec3(.55)*(1.-smoothstep(.05,.6,depth));
	ALBEDO*=1.+.07*ripple*close_up;
	ALBEDO+=vec3(.18)*smoothstep(.34,.4,crest)*max(0.,ripple)*close_up;
	ROUGHNESS=.18+.035*ripple;
	ALPHA=1.;
}
