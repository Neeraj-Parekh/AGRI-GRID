import subprocess, sys, cairosvg
def render(pcb, png, layers, width=1600, mirror=False):
    svg = png.replace('.png', '.svg')
    cmd = ['kicad-cli','pcb','export','svg','--page-size-mode','2','--exclude-drawing-sheet','-l',layers,'-o',svg,pcb]
    if mirror: cmd.insert(4,'--mirror')
    subprocess.run(cmd, check=True, capture_output=True)
    cairosvg.svg2png(url=svg, write_to=png, output_width=width, background_color='white')
if __name__=='__main__':
    render(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv)>4 else 1600)
