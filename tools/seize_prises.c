/* SYMBIOSE — tools/seize_prises.c : faire croire à Godot que la carte graphique n'a que 16 prises
 * de texture par shader (GL_MAX_TEXTURE_IMAGE_UNITS), comme sur le PC de Nico ; la VM en a 32.
 * Godot réserve les dernières prises : un shader qui en prend trop y lit du blanc, en silence
 * (31/12/2026 : « la terre est jaune partout »). À rejouer dès qu'un shader gagne une texture :
 *   gcc -shared -fPIC -o /tmp/seize.so tools/seize_prises.c -ldl
 *   LD_PRELOAD=/tmp/seize.so tools/capture_vm.sh -b full -w 12 -z 0.5 -n 6
 * Le godot.log doit dire « [u16] prises 32 -> 16 ». */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <string.h>
#include <stdio.h>
typedef void (*giv)(unsigned,int*); typedef void* (*gpa)(const unsigned char*);
static giv r_giv; static gpa r_gpa;
static void *(*real)(void*,const char*);
static void my_giv(unsigned p,int*v){ r_giv(p,v); if(p==0x8872){fprintf(stderr,"[u16] prises %d -> 16\n",*v);*v=16;} }
static void* my_gpa(const unsigned char*n){ void*f=r_gpa(n); if(f&&!strcmp((const char*)n,"glGetIntegerv")){r_giv=(giv)f;return (void*)my_giv;} return f; }
void* dlsym(void*h,const char*n){ if(!real) real=dlvsym(RTLD_NEXT,"dlsym","GLIBC_2.2.5"); void*f=real(h,n);
 if(f&&!strcmp(n,"glGetIntegerv")){r_giv=(giv)f;return (void*)my_giv;}
 if(f&&(!strcmp(n,"glXGetProcAddressARB")||!strcmp(n,"glXGetProcAddress"))){r_gpa=(gpa)f;return (void*)my_gpa;} return f; }
