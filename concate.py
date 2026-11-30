import os
from os.path import join as pathjoin
import shutil
import sys
import subprocess
import re

class bcolors:
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def get_format(link):
    vformats = ['.mp4', '.mov']
    if os.path.splitext(link)[1] in vformats:
        return True
    else:
        return False


def video_detect(link):
    format_list = ['.mp4', '.mov', '.wav', '.mxf', '.avi', '.mkv', '.vob', '.ac3', '.m2ts', '.aac', '.flac', '.m4v', '.mpg', '.mp3', '.ts', '.m4a', '.m2t', '.avc', '.mts', '.mka']
    if link[link.rfind('.'):].lower() in format_list:
        return True
    else:
        return False

    
def progress_bar( prog, volume, info=''):
    progress =int( prog*(100/volume))
    probar = f"[{progress*'#' + (99 - progress)*'.'}]"
    sys.stdout.write('\r'+ info+'  '+probar)

def get_export_folder(link):
    if os.name == 'nt':
        drives = [ chr(x) + ":" for x in range(65,91) if os.path.exists(chr(x) + ":") ]
        for dr in drives:
            for fold in os.listdir(f'{dr}\\\\'):
                if 'export' in fold.lower():
                    exp_folder = pathjoin(dr, fold)
    else:
        exp_folder = '/home/dell_ubuntu/export'
    os.mkdir(exp_folder) if not os.path.isdir(exp_folder) else 1
    if 'split' in ''.join(sys.argv):
        dir_name = link.replace('\\', '_').replace(' ', '_').replace(':', '').replace('/', '_')
        exp_folder = pathjoin(exp_folder, dir_name)
    else:
        exp_folder = pathjoin(exp_folder, 'Convert')
        if os.path.isdir(exp_folder):
            shutil.rmtree(exp_folder) # del convert folder
    os.mkdir(exp_folder) if not os.path.isdir(exp_folder) else 1 
    print(exp_folder)
    return exp_folder


def get_dur(link, shape=True):
    shapeform = ''
    if shape == True:
        shapeform = '-sexagesimal'
    code = f'ffprobe -v error -show_entries format=duration {shapeform} -of default=noprint_wrappers=1:nokey=1 "{link}"'
    cmd = f'{code}'
    timecode = ''
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, 
                               stderr=subprocess.STDOUT, universal_newlines=True, encoding='utf-8', shell=True)
    for line in process.stdout:
        timecode += line
    return timecode.strip()


def create_sub( source_path, exp_path):
    title_dir = pathjoin(os.path.split(exp_path)[0], 'Tilte')
    title_name = f'{os.path.splitext(os.path.split(exp_path)[1])[0]}.srt'
    os.mkdir(title_dir) if not os.path.isdir(title_dir) else 1
    sub_path = pathjoin(title_dir, title_name)
    timecode = get_dur(source_path).replace('.', ',')[:11]
    subtitle = f'1\n00:00:00,000 --> 0{timecode}\n{os.path.split(source_path)[1]}\n\n'
    with open(sub_path, 'w', encoding='utf-8') as subfile:
        subfile.write(subtitle)
    return sub_path


def get_compare(source_file, exp_file):
    status = f'{bcolors.GREEN}Yes{bcolors.END}' 

    src_dur = get_dur(source_file, shape=False)
    if src_dur.replace('.', '').isdigit():
        src_dur = float(get_dur(source_file, shape=False))
        exp_dur = float(get_dur(exp_file, shape=False))
        if src_dur - exp_dur < 0.1:
            return f'{bcolors.GREEN}{os.path.split(source_file)[1]} {src_dur} = {exp_dur} YES{bcolors.END}'
        else:
            return f'{bcolors.RED}{os.path.split(source_file)[1]} {src_dur} != {exp_dur} No{bcolors.END}'
    else:
        return f'{bcolors.RED}{os.path.split(source_file)[1]} VIDEO FILE CRASHED MOOV ATOM NOT FOUND{bcolors.END}'

def convert_video(path_src, path_exp, subtitle, codec='', lut=False): # downloads/C1089.MP4 export/C1089.mp4 True
    filters = ''
    input_sub = ''
    if subtitle:
        title_name = create_sub(path_src,  path_exp)
        input_sub = f'-i "{title_name}" '
        subtitle = f' -c:s mov_text -metadata:s:s:0 handler_name="Таймкоды"' 
    if 'lut' in ''.join(sys.argv) or lut==True:
        lut_list = [each for each in os.listdir() if os.path.splitext(each)[1]=='.cube']
        if lut_list:
            filters = "scale=1920:1080"
            filters += f", lut3d={lut_list[0]}"
            filters = f'-vf "{filters}"'
            # filters += ", lut3d=luts//From_SLog2SGumut_To_SLog2-709_.cube"
        else:    
            input('lut_not finded')
    if 'h265' in ''.join(sys.argv) or codec=='h265':
        vcodec = '-c:v libx265 -vtag hvc1 -x265-params log-level=none ' 
    else:
        vcodec = '-c:v h264 -profile:v baseline'
    code = f'ffmpeg -v error -stats  -i "{path_src}" {input_sub} -c:a aac -rf64 auto {vcodec} -preset ultrafast  -pix_fmt yuv420p -crf 25 {filters} {subtitle} -y "{path_exp}"'
    return code


def collect_video(exp_folder, path):
    mylist = ''
    keywords =  ['сони', 'коп', 'кенон', 'ВИДЕО', 'видео', 'КЕНОН', 'СОНИ', 'sony', 'КОП' ]
    for each in keywords:
        path_pice = os.path.split(path)[1]
        if path_pice in keywords:
            path_pice =  os.path.split(path)[0]
    file_name = f'СЫРОЙ{os.path.split(path_pice)[1]}'
    list_files = sorted(os.listdir(exp_folder))
    for each_file in list_files:
        if video_detect(each_file):
                mylist += f"file '{pathjoin(os.path.split(exp_folder)[1],  each_file)}'\n"
    print(mylist)
    with open (pathjoin(os.path.split(exp_folder)[0],  'mylist.txt'), 'w', encoding='utf-8') as video_list_file:
        video_list_file.write(mylist)
    final_code = F'ffmpeg -f concat -safe 0 -i "{pathjoin(os.path.split(exp_folder)[0], "mylist.txt")}" -codec copy -y -map 0:v -map 0:a -map 0:s "{pathjoin(os.path.split(exp_folder)[0], file_name)}.mp4"'
    os.system(final_code)            
    print(final_code)


if __name__ == "__main__":
    if '-h' in ''.join(sys.argv) or 'help' in ''.join(sys.argv):
        print('h265 - render with hevc')
        print('split - render split clips in folder')
        print('lut - render with lut')
    else:
        os.system('nano concate_links.txt')
        with open('concate_links.txt', 'r', encoding='utf-8') as link_file:
            for link in link_file:
                link = link.strip()
                exp_folder = get_export_folder(link)
                video_list = ''    
                list_files = os.listdir (link)  
                # print(list_files)
                countdown =0
                for each_file in list_files:
                    countdown += 1
                    subfile = False
                    if '.mp4'in each_file.lower() or '.mov' in each_file.lower() or '.braw' in each_file.lower():
                        video_list += f"file '{each_file}'\n"
                        end_file = f"{os.path.splitext(each_file)[0]}.mp4"
                        end_name = pathjoin(exp_folder, end_file)
                        if 'split' not in ''.join(sys.argv):
                            subfile = True
                        if end_file not in os.listdir(exp_folder):
                            each_convert = convert_video(pathjoin(link, each_file), end_name, subtitle=subfile)
                            progress_bar(countdown, len(list_files), info=f'rendering - {each_file} {countdown} in {len(list_files)}')
                            os.system(each_convert)
                        print(get_compare(pathjoin(exp_folder, each_file), end_name))
                if 'split' not in ''.join(sys.argv):
                    collect_video(exp_folder, link)



