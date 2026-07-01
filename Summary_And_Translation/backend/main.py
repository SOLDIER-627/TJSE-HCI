from ASR import WhisperASR
from GPT import ChatGPT
from Role import Secretary, SummaryWriter, MinutesEditor, Translator
from config import Config
import argparse
import os

# 初始化配置和GPT客户端
config = Config()
# 这里用通义千问，chatgpt不稳定
client = ChatGPT(api_key=config.api_key,
                 model="qwen-turbo",
                 base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
                 )
class NoAudioError:
    pass


# 解析命令行参数
parser = argparse.ArgumentParser()
parser.add_argument('--audio', help='The record path. (Recommended .wav and .mp3)')
parser.add_argument('--output_file', help='The output file path. default output.md')
parser.add_argument('--language', help='The language of the record, default english.')
parser.add_argument('--device', help='The automatic speed recognition model running on.')
parser.add_argument('--batch_size', help='The batch size of asr model. default 16.')
parser.add_argument('--clip_length', help='Length of each cut clip. default 6000.')
parser.add_argument('--clip_abandoned',
                    help='The length of the shortest clip, below which it will be discarded. default 1000.')
parser.add_argument('--word_level_timestamps', help='Output word level timestamps. default false.')
parser.add_argument('--no_cache',
                    help='Results that are already cached without using ASR are also not generated. default false.')
parser.add_argument('--minutes_template', help='Minutes template file path.')
args = parser.parse_args()

# 检查是否提供了音频文件
if args.audio is None:
    raise (NoAudioError('You must provide an audio file.'))

# 提取命令行参数
audio = args.audio
language = args.language

# 修改默认输出路径为 frontend/public 文件夹
PROJECT_ROOT = os.path.dirname(os.path.abspath(os.path.join(__file__, os.pardir)))  # 获取 frontend 目录
PUBLIC_DIR = os.path.join(PROJECT_ROOT, "frontend/public")  # frontend/public 目录
output_file = args.output_file if args.output_file else os.path.join(PUBLIC_DIR, "output.md")
translate_file = args.output_file if args.output_file else os.path.join(PUBLIC_DIR, "translation.md")

batch_size = int(args.batch_size) if args.batch_size else None
device = args.device
clip_length = int(args.clip_length) if args.clip_length else 6000
clip_abandoned = int(args.clip_abandoned) if args.clip_abandoned else 1000
word_level_timestamps = bool(args.word_level_timestamps)
no_cache = bool(args.no_cache)
minutes_template = args.minutes_template

def write_output(text):
    """根据文本内容生成概要"""
    print('Start to write the minutes.')
    secretary = Secretary(client, minutes_template)
    minutes = secretary.request(text)
    return minutes


def write_summary(text):
    """将文本内容分段并生成每段的摘要"""
    clip_count = len(text) // clip_length + 1 if len(text) % clip_length >= clip_abandoned else len(
        text) // clip_length
    clips = [text[
             (clip_length * i): (clip_length * (i + 1)) if len(text) > (clip_length * (i + 1) - 1) else len(
                 text)] for i in range(clip_count)]
    print(
        f'There are {len(text)} letter in this paragraph, and it will be divided into {clip_count} short sections.')

    summary = ''
    summary_writer = SummaryWriter(client)
    for i in range(len(clips)):
        summary += f'## the f{i + 1} segment: \n{summary_writer.request(clips[i])}\n'
        print(f'Finish the {i + 1} segment summary.')
    return summary


def check_output(summary: str, output: str):
    """将文本内容和概要整合并写入文件"""
    minutes_editor = MinutesEditor(client, minutes_template)
    # 生成最终文本概要
    final_minutes = minutes_editor.request(f'## Summary\n{summary} \n\n## Minutes\n{output}')
    # 保存原始文本概要
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(final_minutes)
    # 生成并保存翻译
    translator = Translator(client)
    translated_minutes = translator.request(final_minutes)
    with open(translate_file, 'w', encoding='utf-8') as f:
        f.write(translated_minutes)



def asr():
    """执行自动语音识别，将音频转换为文本"""
    # 确保缓存目录存在
    os.makedirs('.asr_cache', exist_ok=True)

    # 检查是否有缓存结果
    if os.path.exists(f'./.asr_cache/{os.path.basename(audio)}_cache.txt'):
        print(f'Use {audio} ASR cache.')
        with open(f'./.asr_cache/{os.path.basename(audio)}_cache.txt', 'r', encoding='utf-8') as f:
            return f.read()

    # 初始化ASR模型并执行语音识别
    asr = WhisperASR(language=language, batch_size=batch_size, device=device,
                     word_level_timestamps=word_level_timestamps)
    print(f'using {asr.device}. Start the ASR task.')
    meeting_text = ','.join(list(map(lambda x: x['text'], asr(audio))))

    # 保存结果到缓存
    if not no_cache:
        with open(f'.asr_cache/{os.path.basename(audio)}_cache.txt', 'w', encoding='utf-8') as f:
            f.write(meeting_text)
    return meeting_text


if __name__ == '__main__':
    # 主流程：音频转文本 -> 生成摘要 -> 生成文本概要 -> 保存结果（原文+翻译）
    meeting_text = asr()
    summary = write_summary(meeting_text)
    output = write_output(summary)
    check_output(summary, output)