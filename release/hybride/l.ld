ENTRY(efi_main)
SECTIONS { . = 0x1000; .all : { *(.text.efi_main) *(.text*) *(.rodata*) *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) } }
