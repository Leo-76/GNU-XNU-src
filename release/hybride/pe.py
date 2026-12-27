import struct,sys,subprocess
elf,out=sys.argv[1],sys.argv[2]
subprocess.check_call(['x86_64-elf-objcopy','-O','binary',elf,'flat.bin'])
d=open('flat.bin','rb').read()
nm=subprocess.check_output(['x86_64-elf-nm',elf]).decode()
ent=[int(l.split()[0],16) for l in nm.splitlines() if l.split()[-1]=='efi_main'][0]
pad=(-len(d))%512; d+=b'\0'*pad
vs=(len(d)+0xfff)&~0xfff
hdr=bytearray(0x200)
hdr[0:2]=b'MZ'; struct.pack_into('<I',hdr,0x3c,0x80)
o=0x80; hdr[o:o+4]=b'PE\0\0'; o+=4
struct.pack_into('<HHIIIHH',hdr,o,0x8664,1,0,0,0,240,0x0022); o+=20
opt=struct.pack('<HBBIIIII',0x20b,0,0,len(d),0,0,ent,0x1000)
opt+=struct.pack('<QIIHHHHHHIIIIHHQQQQII',0x140000000,0x1000,0x200,0,0,0,0,6,0,0,0x1000+vs,0x200,0,10,0x0,0x100000,0x1000,0x100000,0x1000,0,16)
opt+=b'\0'*(16*8)
hdr[o:o+len(opt)]=opt; o+=len(opt)
hdr[o:o+8]=b'.text\0\0\0'; struct.pack_into('<IIIIIIHHI',hdr,o+8,vs,0x1000,len(d),0x200,0,0,0,0,0xE0000020)
open(out,'wb').write(bytes(hdr)+d)
print('taille',len(hdr)+len(d),'entrée',hex(ent))
