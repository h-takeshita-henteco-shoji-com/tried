// Orthographic triangle renderer for technical views. Y up, Z toward the viewer.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
struct V{
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit()const{return *this*(1.f/sqrtf(max(1.e-20f,dot(*this))));}
};
extern "C" void draw(int w,int h,int nv,int nf,V* v,int* f,V* rgb,unsigned char* pix){
    vector<float> depth(w*h,-1e8f);
    vector<V> normals(nv);
    for(int i=0;i<nf;i++){
        auto t=f+3*i;
        V n=(v[t[1]]-v[t[0]]).cross(v[t[2]]-v[t[0]]).unit();
        for(int k=0;k<3;k++)normals[t[k]]=normals[t[k]]+n;
    }
    for(auto& n:normals)n=n.unit();
    for(int j=0;j<w*h;j++){
        int dy=9*(j/w)/h;
        pix[3*j]=240-dy;pix[3*j+1]=246-dy;pix[3*j+2]=247-dy;
    }
    for(int i=0;i<nf;i++){
        auto t=f+3*i;
        V a=v[t[0]],b=v[t[1]],c=v[t[2]],p=b-a,q=c-a;
        float det=p.x*q.y-q.x*p.y;
        if(abs(det)<1e-6)continue;
        int x0=max(0,int(min({a.x,b.x,c.x}))),x1=min(w-1,int(max({a.x,b.x,c.x})));
        int y0=max(0,int(min({a.y,b.y,c.y}))),y1=min(h-1,int(max({a.y,b.y,c.y})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            float u=((x-a.x)*q.y-(y-a.y)*q.x)/det;
            float r=((y-a.y)*p.x-(x-a.x)*p.y)/det;
            if(u<0||r<0||u+r>1)continue;
            int j=y*w+x;
            float z=a.z+u*p.z+r*q.z;
            if(z<depth[j])continue;
            depth[j]=z;
            V n=(normals[t[0]]*(1-u-r)+normals[t[1]]*u+normals[t[2]]*r).unit();
            if(n.z<0)n=n*(-1);
            float l=n.dot({-.44f,-.61f,.66f});
            float k=.50f+.48f*max(l,0.f)+.065f*floorf((l+1)*2)+.07f*max(0.f,n.x);
            if(n.z<.15f)k*=.71f;
            V color=rgb[i]*k;
            pix[j*3]=min(255.f,color.x);pix[j*3+1]=min(255.f,color.y);pix[j*3+2]=min(255.f,color.z);
        }
    }
}
