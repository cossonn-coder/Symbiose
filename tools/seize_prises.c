/* SYMBIOSE — tools/seize_prises.c : dire combien de prises de texture par shader le jeu voit
 * (GL_MAX_TEXTURE_IMAGE_UNITS), et en baisser le nombre sur demande. Le PC de Nico en a 16, la VM 32.
 * Godot réserve les dernières prises : un shader qui en prend trop y lit du blanc, en silence
 * (31/12/2026 : « la terre est jaune partout »).
 * Préchargé devant Godot par tools/capture_vm.sh, qui le compile. Plafond dans SYMBIOSE_PRISES :
 * 16 avec `--seize`, vide = aucun plafond. Écrit « prises de texture : N » dans godot.log. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
typedef void (*giv)(unsigned,int*); typedef void* (*gpa)(const unsigned char*);
static giv r_giv; static gpa r_gpa; static int plafond;
static void *(*real)(void*,const char*);
/* Lu avant main. Le pont Python, lancé par Godot, ne doit pas hériter du préchargement. */
__attribute__((constructor)) static void demarrer(void){
 const char*p=getenv("SYMBIOSE_PRISES"); plafond=p?atoi(p):0; unsetenv("LD_PRELOAD"); }
static void my_giv(unsigned p,int*v){ r_giv(p,v); if(p!=0x8872) return;
 int carte=*v; if(plafond>0&&carte>plafond) *v=plafond;
 fprintf(stderr,"prises de texture : %d (la carte en a %d)\n",*v,carte); }
static void* my_gpa(const unsigned char*n){ void*f=r_gpa(n); if(f&&!strcmp((const char*)n,"glGetIntegerv")){r_giv=(giv)f;return (void*)my_giv;} return f; }
void* dlsym(void*h,const char*n){ if(!real) real=dlvsym(RTLD_NEXT,"dlsym","GLIBC_2.2.5"); void*f=real(h,n);
 if(f&&!strcmp(n,"glGetIntegerv")){r_giv=(giv)f;return (void*)my_giv;}
 if(f&&(!strcmp(n,"glXGetProcAddressARB")||!strcmp(n,"glXGetProcAddress"))){r_gpa=(gpa)f;return (void*)my_gpa;} return f; }
