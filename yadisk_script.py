import yadisk
import os
from concate import convert_video, get_compare, collect_video, video_detect, get_dur
from dotenv import load_dotenv
import sys

load_dotenv() 
token = os.getenv('token')
disk = yadisk.Client(token=token)



def chek_exp(files, dow_dir, exp_dir):
    script_errors = []
    dow_list = os.listdir(dow_dir)
    exp_list = os.listdir(exp_dir)
    exp_list = [os.path.splitext(each)[0] for each in exp_list ]
    for each in files:
        local_size = os.path.getsize(os.path.join(dow_dir, each['name']))
        if each['name'] not in dow_list:
            print('download -', each['name'])
            disk.download(each['path'], os.path.join(dow_dir, each['name']))
        if each['size'] != local_size:
            print(each['size'], local_size)
            print(each['path'], os.path.join(dow_dir, each['name']))
            disk.download(each['path'], os.path.join(dow_dir, each['name']))
        if each['size'] == local_size and 'moov atom not found' in get_dur(os.path.join(dow_dir, each['name'])):
            script_errors.append(f"{each['name']} video file crashed, i delete him")
            print(script_errors[-1])
            os.remove(os.path.join(dow_dir, each['name']))
            continue
        src_path = os.path.join(dow_dir, each['name'])
        exp_path = os.path.join(exp_dir, f'{os.path.splitext(each['name'])[0]}.mp4')
        if os.path.splitext(each['name'])[0] not in exp_list or os.path.getsize(exp_path) < 5000:
            print(os.path.splitext(each['name'])[0])
            addlut = True if 'lut' in ''.join(sys.argv) else False
            code = convert_video(src_path, exp_path, subtitle=True, codec='h265', lut=addlut)
            os.system(code)
        print(get_compare(src_path, exp_path))

def get_list():
    os.system('nano links_yadisk.txt')
    with open('links_yadisk.txt', 'r', encoding='utf-8') as lines_list:
        lines_list = lines_list.readlines()
    return lines_list

def upload_exp(path, exp_dir):
    yan_exp_path = f'{path}_h265'
    local_exp_list = os.listdir(exp_dir)
    disk_files = disk.listdir(os.path.split(path)[0])
    if os.path.split(yan_exp_path)[1] not in disk_files:
        disk.mkdir(yan_exp_path)
    yan_exp_list = disk.listdir(yan_exp_path)
    for each in local_exp_list:
        if each not in yan_exp_list:
            print(each, 'not in disc')




if __name__ == "__main__":
    path_list = get_list()
    for path in path_list:
        path = path.strip()
        if path:
            with disk:
                # Проверяет, валиден ли токен
                dir_path = path.strip('/').replace(' ', '_').replace('/', '_')
                dow_dir = os.path.join(dir_path, 'downloads')
                exp_dir = os.path.join(dir_path, 'export')
                os.mkdir(dir_path) if not os.path.isdir(dir_path) else 1
                os.mkdir(dow_dir) if not os.path.isdir(dow_dir) else 1
                os.mkdir(exp_dir) if not os.path.isdir(exp_dir) else 1
                dow_list = os.listdir(dow_dir)
                files = disk.listdir(path)
                for each in files:
                    each = each['name']
                    dow_file = os.path.join(dow_dir, each)
                    exp_file = os.path.join(exp_dir, f'{os.path.splitext(each)[0]}.mp4')
                    if video_detect(each) and each not in dow_list:
                        sys.stdout.write(f'{each} Download...\r')
                        for i in range(10):
                            try:
                                disk.download(os.path.join(path, each), dow_file)
                                break
                            except:
                                continue
                        addlut = True if 'lut' in ''.join(sys.argv) else False
                        code = convert_video(dow_file, exp_file, subtitle=True, codec='h265', lut=addlut)
                        os.system(code)
                        print(get_compare(dow_file, exp_file))
            chek_exp(disk.listdir(path), dow_dir, exp_dir)
            print(sys.argv)
            if 'collect' in ''.join(sys.argv):
                collect_video(exp_dir, path)
            upload_exp(path, exp_dir)


