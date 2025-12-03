"""
统一的查看器工具函数
"""
import os
import sys
import tty
import termios

def get_key():
    """读取单个按键"""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    except:
        ch = input("Enter command (z=prev, c=next, x=reload, q=quit): ").strip()[:1]
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_separator(char="-", length=60):
    """打印分隔线"""
    print(char * length)

def print_header(sample, index, total):
    """打印统一的头部"""
    print(f"样本 {index + 1}/{total} (ID: {sample.get('id', 'N/A')})")
    print(f"难度: {sample.get('difficulty', 'N/A')}")
    print_separator()

def print_footer():
    """打印统一的底部"""
    print_separator()
    print("[z] 上一个  [c] 下一个  [x] 刷新  [q] 退出")

def print_ascii_art(sample, key_names):
    """打印ASCII艺术（尝试多个可能的键名）"""
    ascii_art = None
    for key in key_names:
        if key in sample:
            ascii_art = sample[key]
            break
    
    if ascii_art:
        if isinstance(ascii_art, list):
            for line in ascii_art:
                print(line)
        else:
            print(ascii_art)
    else:
        print("无ASCII艺术")

def print_questions(sample):
    """打印问题和答案"""
    questions = sample.get('questions', [])
    if questions:
        q = questions[0]
        print(f"问题: {q.get('question', 'N/A')}")
        print(f"答案: {q.get('answer', 'N/A')}")
    else:
        print("无问题")

