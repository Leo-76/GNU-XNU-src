/* Menu de démarrage texte (UEFI) : charge l'un des chargeurs LDRn.EFI (copies du chargeur XNU,
   chacun lisant son propre fichier boot-argN.txt). Sans logo. Compilé sans bibliothèque. */
typedef unsigned long long U64; typedef unsigned int U32; typedef unsigned short C16, U16; typedef unsigned char U8;
#define API __attribute__((ms_abi))
typedef struct { U16 sc; C16 ch; } KEY;
typedef struct TOUT TOUT;
struct TOUT { U64 (API *Reset)(TOUT*,U8); U64 (API *Out)(TOUT*,const C16*); U64 (API *Test)(TOUT*,const C16*);
  U64 (API *Query)(TOUT*,U64,U64*,U64*); U64 (API *SetMode)(TOUT*,U64); U64 (API *Attr)(TOUT*,U64);
  U64 (API *Clear)(TOUT*); U64 (API *Pos)(TOUT*,U64,U64); U64 (API *Cursor)(TOUT*,U8); void *Mode; };
typedef struct TIN TIN;
struct TIN { U64 (API *Reset)(TIN*,U8); U64 (API *Read)(TIN*,KEY*); void *Wait; };
typedef struct { void *hdr[3]; void *vendor; U32 rev, pad; void *cinh; TIN *cin; void *couth; TOUT *cout; void *errh; void *err; void **rt; void **bs; } ST;
typedef struct { U32 a; U16 b, c; U8 d[8]; } GUID;
static const GUID G_LI = {0x5B1B31A1,0x9562,0x11D2,{0x8E,0x3F,0x00,0xA0,0xC9,0x69,0x72,0x3B}};
static const GUID G_FS = {0x964E5B22,0x6459,0x11D2,{0x8E,0x39,0x00,0xA0,0xC9,0x69,0x72,0x3B}};
typedef struct FILE_ FILE_;
struct FILE_ { U64 rev; U64 (API *Open)(FILE_*,FILE_**,const C16*,U64,U64); U64 (API *Close)(FILE_*); void *del;
  U64 (API *Read)(FILE_*,U64*,void*); };
typedef struct SFS { U64 rev; U64 (API *Open)(struct SFS*,FILE_**); } SFS;

static ST *S; static void *IMG; static int VAR_;
#define BS(i) (S->bs[i])
typedef U64 (API *F1)(U64,U64); typedef U64 (API *F2)(void*,const GUID*,void**);

static void put(int x,int y,const C16*s){ S->cout->Pos(S->cout,x,y); S->cout->Out(S->cout,s); }
static void rep(int x,int y,C16 c,int n){ C16 b[2]; b[0]=c; b[1]=0; for(int i=0;i<n;i++) put(x+i,y,b); }
static int ERRC; static int OX; static int W=74;
static const C16 *entry(int i){
  switch(i){
  case 0: return L"1. Console GNU (programmes GNU de Debian)        [Entrée]";
  case 1: return L"2. Console XNU (programmes Darwin de PureDarwin)";
  case 2: return L"3. Mode sans échec (GNU)";
  case 3: return L"4. Console série (GNU)";
  case 4: return L"5. Redémarrer";
  case 5: return L"Noyau : 6. kernel (1 sur 1)";
  default: return L"Options : 7. Voir les options de démarrage";
  }
}
static int ypos(int i){ return i<5 ? 5+i : (i==5 ? 11 : 12); }
static void draw_item(int i,int sel){
  S->cout->Attr(S->cout, i==sel ? 0x70 : 0x07);
  put(OX+3, ypos(i), entry(i));
  /* complète la ligne pour la surbrillance */
  S->cout->Attr(S->cout, 0x07);
}
static void frame(const C16 *title){
  S->cout->Attr(S->cout,0x07); S->cout->Clear(S->cout);
  put(OX,1,L"┌"); rep(OX+1,1,L'─',W-2); put(OX+W-1,1,L"┐");
  for(int y=2;y<=15;y++){ put(OX,y,L"│"); put(OX+W-1,y,L"│"); }
  put(OX,16,L"└"); rep(OX+1,16,L'─',W-2); put(OX+W-1,16,L"┘");
  put(OX+3,2,title);
  rep(OX+1,3,L'─',W-2);
}
static void num(int n,C16*b){ b[0]=L'0'+(n/10%10); b[1]=L'0'+(n%10); b[2]=0; if(b[0]==L'0') b[0]=L' '; }
static void tick_line(int n,int paused){
  C16 b[4]; num(n,b);
  rep(OX,18,L' ',W);
  S->cout->Attr(S->cout,0x0B);
  if(paused) put(OX,18,L"En pause. [Espace] pour reprendre, [Entrée] pour démarrer.");
  else { put(OX,18,L"Démarrage automatique dans"); put(OX+27,18,b); put(OX+30,18,L"secondes. [Espace] pour mettre en pause"); }
  S->cout->Attr(S->cout,0x07);
}
static int load_run(int n){
  void *li, *fs; FILE_ *root,*f; void *buf, *h2, *li2;
  C16 path[24]; const C16 *p=L"\\EFI\\BOOT\\LDR1.EFI"; int k=0; while(p[k]){path[k]=p[k];k++;} path[k]=0; path[k-5]=L'0'+n;
  if(((F2)BS(19))(IMG,&G_LI,&li)) return 1;
  void *dev=((void**)li)[3];
  if(((F2)BS(19))(dev,&G_FS,&fs)) return 2;
  if(((SFS*)fs)->Open((SFS*)fs,&root)) return 3;
  if(root->Open(root,&f,path,1,0)) return 4;
  U64 (API *pool)(U64,U64,void**)=(void*)BS(8);
  if(pool(2,1<<20,&buf)) return 5;
  U64 sz=1<<20; if(f->Read(f,&sz,buf)) return 6;
  U64 (API *ld)(U8,void*,void*,void*,U64,void**)=(void*)BS(25);
  if(ld(0,IMG,0,buf,sz,&h2)) return 7;
  ((F2)BS(19))(h2,&G_LI,&li2);
  ((void**)li2)[3]=dev; ((void**)li2)[4]=0;
  U64 (API *st)(void*,U64*,C16**)=(void*)BS(26);
  S->cout->Clear(S->cout);
  return (int)(st(h2,0,0)) ? 8 : 0;
}
static void page_args(void){
  /* affiche les arguments de chaque entrée (lus dans boot-argN.txt) */
  frame(L"Options de démarrage");
  void *li,*fs; FILE_ *root,*f;
  ((F2)BS(19))(IMG,&G_LI,&li); void *dev=((void**)li)[3];
  int ok = !((F2)BS(19))(dev,&G_FS,&fs) && !((SFS*)fs)->Open((SFS*)fs,&root);
  for(int n=1;n<=4;n++){
    C16 path[32]; const C16*p=L"\\EFI\\BOOT\\boot-arg1.txt"; int k=0; while(p[k]){path[k]=p[k];k++;} path[k]=0; path[18]=L'0'+n;
    C16 hd[4]; hd[0]=L'0'+n; hd[1]=L'.'; hd[2]=0; put(OX+3,2+n*3,hd);
    if(ok && !root->Open(root,&f,path,1,0)){
      U8 b[200]; U64 sz=199; f->Read(f,&sz,b); b[sz]=0; C16 w[70]; int m=0;
      while(m<(int)sz && m<64 && b[m]>=32){ w[m]=b[m]; m++; } w[m]=0; put(OX+6,2+n*3,w); C16 w2[70]; int m2=0; while(m+m2<(int)sz && m2<64 && b[m+m2]>=32){ w2[m2]=b[m+m2]; m2++; } w2[m2]=0; put(OX+6,3+n*3,w2); f->Close(f);
    } else put(OX+6,2+n*3,L"(illisible)");
  }
  put(OX+3,18,L"[Échap] ou [Entrée] : retour");
  KEY k; void *ev=S->cin->Wait; U64 idx;
  for(;;){ ((U64(API*)(U64,void**,U64*))BS(12))(1,&ev,&idx); S->cin->Read(S->cin,&k); if(k.sc==0x17||k.ch==13||k.ch==27) break; }
}
static void page_kernel(void){
  frame(L"Noyau");
  put(OX+3,5,L"Noyau : \\EFI\\BOOT\\kernel (un seul noyau).");
  put(OX+3,6,L"XNU 20.5.0, couche Linux (osfmk/linux), appels Linux et appels Darwin.");
  put(OX+3,15,L"[Échap] ou [Entrée] : retour");
  KEY k; void *ev=S->cin->Wait; U64 idx;
  for(;;){ ((U64(API*)(U64,void**,U64*))BS(12))(1,&ev,&idx); S->cin->Read(S->cin,&k); if(k.sc==0x17||k.ch==13||k.ch==27) break; }
}
U64 API efi_main(void *img, ST *st){
  S=st; IMG=img;
#ifdef VARIANT
  VAR_=VARIANT;
#endif
  U64 cols=80,rows=25; S->cout->Query(S->cout,0,&cols,&rows);
  OX = cols>W ? (int)(cols-W)/2 : 0;
  S->cout->Cursor(S->cout,0);
  int sel=0, left=10, paused=0;
  void *ev; U64 idx;
  ((U64(API*)(U32,U64,void*,void*,void**))BS(10))(0x80000000u,8,0,0,&ev);
  ((U64(API*)(void*,U32,U64))BS(11))(ev,1,10000000ULL);
  void *evs[2]; evs[0]=S->cin->Wait; evs[1]=ev;
  int redraw=1;
  for(;;){
    if(redraw){
      frame(L"Menu de démarrage : GNU et XNU sur noyau hybride");
      for(int i=0;i<7;i++) draw_item(i,sel);
      put(OX+3,14,L"Touches : 1 à 7, flèches haut/bas, [Entrée]");
      put(OX+3,15,L"Système en mémoire (rd=md0), 1 processeur. Compte root / root.");
      tick_line(left,paused); redraw=0; if(ERRC){ C16 e[4]; num(ERRC,e); put(OX+3,19,L"Échec du chargement, code"); put(OX+30,19,e); }
    }
    ((U64(API*)(U64,void**,U64*))BS(12))(2,evs,&idx);
    int act=-1;
    if(idx==1){ if(!paused){ left--; tick_line(left,0); if(left<=0) act=sel; } }
    else {
      KEY k; if(S->cin->Read(S->cin,&k)) continue;
      if(!paused && left<10 && 0) {}
      if(k.ch==L' '){ paused=!paused; if(!paused) left=10; tick_line(left,paused); continue; }
      if(!(k.sc==1||k.sc==2||k.ch==13||(k.ch>=L'1'&&k.ch<=L'7'))) continue;
      paused=1; tick_line(left,1);
      int old=sel;
      if(k.sc==1 && sel>0) sel--; else if(k.sc==2 && sel<6) sel++;
      else if(k.ch>=L'1' && k.ch<=L'7'){ sel=k.ch-L'1'; act=sel; }
      else if(k.ch==13) act=sel;
      if(old!=sel){ draw_item(old,sel); draw_item(sel,sel); }
    }
    if(act>=0){
      if(act<=3){ int r=load_run(act+1); S->cout->Attr(S->cout,0x07); ERRC=r; redraw=1; paused=1; }
      else if(act==4){ ((void(API*)(U32,U64,U64,void*))S->rt[13])(0,0,0,0); }
      else if(act==5){ page_kernel(); redraw=1; }
      else { page_args(); redraw=1; }
    }
  }
}
