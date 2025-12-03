#!/usr/bin/env python3
"""
将ASCII艺术数据集渲染为图片格式的增强数据集
"""
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Any
import sys

class ASCIIRenderer:
    """将ASCII文本渲染为图片"""
    
    def __init__(self, font_size: int = 16):
        """
        初始化渲染器
        
        Args:
            font_size: 字体大小
        """
        self.font_size = font_size
        
        # 尝试使用等宽字体
        self.font = None
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/System/Library/Fonts/Courier.dfont",
            "C:\\Windows\\Fonts\\consola.ttf",
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.font = ImageFont.truetype(font_path, font_size)
                    print(f"使用字体: {font_path}")
                    break
                except:
                    continue
        
        if self.font is None:
            print("警告: 未找到等宽字体，使用默认字体")
            self.font = ImageFont.load_default()
        
        # 测量字符实际尺寸（使用等宽字体的标准字符）
        self._measure_char_size()
    
    def _measure_char_size(self):
        """测量字符的实际尺寸"""
        # 创建一个临时图片来测量
        temp_img = Image.new('RGB', (200, 200), color='white')
        draw = ImageDraw.Draw(temp_img)
        
        # 测量单个字符 'M'（通常是最宽的字符）
        bbox = draw.textbbox((0, 0), 'M', font=self.font)
        self.char_width = bbox[2] - bbox[0]
        self.char_height = bbox[3] - bbox[1]
        
        # 对于等宽字体，测量行间距
        bbox_line = draw.textbbox((0, 0), 'M\nM', font=self.font)
        line_height = bbox_line[3] - bbox_line[1]
        self.line_spacing = line_height - self.char_height
        
        print(f"字符尺寸: 宽度={self.char_width}px, 高度={self.char_height}px, 行间距={self.line_spacing}px")
    
    def render_text(self, text_lines: List[str], padding: int = 20) -> Image.Image:
        """
        将文本行渲染为图片（逐字符精确定位，确保等宽）
        
        Args:
            text_lines: 文本行列表
            padding: 边距（像素）
            
        Returns:
            PIL Image对象
        """
        if not text_lines:
            return Image.new('RGB', (100, 100), color='white')
        
        # 计算图片尺寸（使用固定字符宽度和行高）
        max_line_length = max(len(line) for line in text_lines) if text_lines else 0
        num_lines = len(text_lines)
        
        # 使用固定间距
        fixed_line_height = self.char_height + 4  # 添加固定行间距
        
        img_width = max_line_length * self.char_width + 2 * padding
        img_height = num_lines * fixed_line_height + 2 * padding
        
        # 创建最终图片
        img = Image.new('RGB', (img_width, img_height), color='white')
        draw = ImageDraw.Draw(img)
        
        # 绘制文本（逐字符精确定位以保证等宽）
        y = padding
        for line in text_lines:
            x = padding
            # 逐字符绘制，确保每个字符占用固定宽度
            for char in line:
                if char != ' ' and char.strip():  # 跳过空格但保留位置
                    draw.text((x, y), char, fill='black', font=self.font)
                x += self.char_width
            y += fixed_line_height
        
        return img
    
    def render_sample(self, sample: Dict[str, Any]) -> Image.Image:
        """
        渲染一个完整的样本（就像viewer显示的那样）
        
        Args:
            sample: 数据样本字典
            
        Returns:
            PIL Image对象
        """
        lines = []
        
        # 添加样本ID和难度
        lines.append(f"Sample ID: {sample['id']}")
        lines.append(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        lines.append("-" * 60)
        lines.append("")
        
        # 根据不同的数据集类型渲染不同的内容
        dataset_type = self._detect_dataset_type(sample)
        
        if dataset_type == 'tetris_logic':
            lines.extend(self._render_tetris_logic(sample))
        elif dataset_type == 'ascii_mechanism':
            lines.extend(self._render_ascii_mechanism(sample))
        elif dataset_type == 'maze_pathfinding':
            lines.extend(self._render_maze_pathfinding(sample))
        elif dataset_type == '3d_folding':
            lines.extend(self._render_3d_folding(sample))
        elif dataset_type == 'ascii_circuit':
            lines.extend(self._render_ascii_circuit(sample))
        elif dataset_type == 'ascii_jigsaw':
            lines.extend(self._render_ascii_jigsaw(sample))
        elif dataset_type == 'ascii_balance':
            lines.extend(self._render_ascii_balance(sample))
        elif dataset_type == 'ascii_ray_tracing':
            lines.extend(self._render_ascii_ray_tracing(sample))
        elif dataset_type == 'ascii_data_analyst':
            lines.extend(self._render_ascii_data_analyst(sample))
        else:
            # 通用渲染
            lines.extend(self._render_generic(sample))
        
        lines.append("")
        lines.append("-" * 60)
        
        # 添加问题和答案
        if 'questions' in sample and sample['questions']:
            q = sample['questions'][0]
            lines.append("Question:")
            # 将长问题分行
            question_text = q.get('question', '')
            for i in range(0, len(question_text), 60):
                lines.append(question_text[i:i+60])
            lines.append("")
            lines.append(f"Answer: {q.get('answer', 'N/A')}")
        
        return self.render_text(lines)
    
    def _detect_dataset_type(self, sample: Dict) -> str:
        """检测数据集类型"""
        sample_id = sample.get('id', '')
        
        if 'tetris_logic' in sample_id:
            return 'tetris_logic'
        elif 'ascii_mechanism' in sample_id:
            return 'ascii_mechanism'
        elif 'maze_pathfinding' in sample_id:
            return 'maze_pathfinding'
        elif '3d_folding' in sample_id:
            return '3d_folding'
        elif 'ascii_circuit' in sample_id:
            return 'ascii_circuit'
        elif 'ascii_jigsaw' in sample_id:
            return 'ascii_jigsaw'
        elif 'ascii_balance' in sample_id:
            return 'ascii_balance'
        elif 'ascii_ray_tracing' in sample_id:
            return 'ascii_ray_tracing'
        elif 'ascii_data_analyst' in sample_id:
            return 'ascii_data_analyst'
        
        return 'generic'
    
    def _render_tetris_logic(self, sample: Dict) -> List[str]:
        """渲染Tetris Logic样本"""
        lines = []
        
        lines.append(f"Piece Type: {sample.get('piece_type', 'N/A')}")
        lines.append("")
        
        # 渲染方块
        if 'piece_ascii' in sample:
            lines.append("Piece:")
            if isinstance(sample['piece_ascii'], list):
                for line in sample['piece_ascii']:
                    lines.append(line)
            else:
                lines.append(str(sample['piece_ascii']))
            lines.append("")
        
        # 渲染旋转后的方块（如果有）
        if 'rotated_piece_ascii' in sample and sample['rotated_piece_ascii']:
            lines.append("(Best Rotation)")
            if isinstance(sample['rotated_piece_ascii'], list):
                for line in sample['rotated_piece_ascii']:
                    lines.append(line)
            else:
                lines.append(str(sample['rotated_piece_ascii']))
            lines.append("")
        
        # 渲染井
        if 'well_ascii' in sample:
            lines.append("Well:")
            if isinstance(sample['well_ascii'], list):
                for line in sample['well_ascii']:
                    lines.append(line)
            else:
                lines.append(str(sample['well_ascii']))
        
        return lines
    
    def _render_ascii_mechanism(self, sample: Dict) -> List[str]:
        """渲染ASCII Mechanism样本"""
        lines = []
        
        if 'ascii_art' in sample:
            lines.append("Gear System:")
            lines.append("")
            if isinstance(sample['ascii_art'], list):
                for line in sample['ascii_art']:
                    lines.append(line)
            else:
                # 如果是字符串，按换行分割
                for line in str(sample['ascii_art']).split('\n'):
                    lines.append(line)
            lines.append("")
        
        if 'legend' in sample:
            lines.append("Legend:")
            for line in sample['legend']:
                lines.append(line)
        
        return lines
    
    def _render_maze_pathfinding(self, sample: Dict) -> List[str]:
        """渲染Maze Pathfinding样本"""
        lines = []
        
        if 'maze_ascii' in sample:
            lines.append("Maze:")
            lines.append("")
            if isinstance(sample['maze_ascii'], list):
                for line in sample['maze_ascii']:
                    lines.append(line)
            else:
                for line in str(sample['maze_ascii']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_3d_folding(self, sample: Dict) -> List[str]:
        """渲染3D Folding样本"""
        lines = []
        
        if 'ascii_net' in sample:
            lines.append("Net:")
            lines.append("")
            if isinstance(sample['ascii_net'], list):
                for line in sample['ascii_net']:
                    lines.append(line)
            else:
                for line in str(sample['ascii_net']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_ascii_circuit(self, sample: Dict) -> List[str]:
        """渲染ASCII Circuit样本"""
        lines = []
        
        if 'ascii_circuit' in sample:
            lines.append("Circuit:")
            lines.append("")
            if isinstance(sample['ascii_circuit'], list):
                for line in sample['ascii_circuit']:
                    lines.append(line)
            else:
                for line in str(sample['ascii_circuit']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_ascii_jigsaw(self, sample: Dict) -> List[str]:
        """渲染ASCII Jigsaw样本"""
        lines = []
        
        if 'piece_ascii' in sample:
            lines.append("Puzzle Piece:")
            lines.append("")
            if isinstance(sample['piece_ascii'], list):
                for line in sample['piece_ascii']:
                    lines.append(line)
            else:
                for line in str(sample['piece_ascii']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_ascii_balance(self, sample: Dict) -> List[str]:
        """渲染ASCII Balance样本"""
        lines = []
        
        if 'balance_ascii' in sample:
            lines.append("Balance:")
            lines.append("")
            if isinstance(sample['balance_ascii'], list):
                for line in sample['balance_ascii']:
                    lines.append(line)
            else:
                for line in str(sample['balance_ascii']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_ascii_ray_tracing(self, sample: Dict) -> List[str]:
        """渲染ASCII Ray Tracing样本"""
        lines = []
        
        if 'scene_ascii' in sample:
            lines.append("Scene:")
            lines.append("")
            if isinstance(sample['scene_ascii'], list):
                for line in sample['scene_ascii']:
                    lines.append(line)
            else:
                for line in str(sample['scene_ascii']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_ascii_data_analyst(self, sample: Dict) -> List[str]:
        """渲染ASCII Data Analyst样本"""
        lines = []
        
        if 'chart_ascii' in sample:
            lines.append("Chart:")
            lines.append("")
            if isinstance(sample['chart_ascii'], list):
                for line in sample['chart_ascii']:
                    lines.append(line)
            else:
                for line in str(sample['chart_ascii']).split('\n'):
                    lines.append(line)
        
        return lines
    
    def _render_generic(self, sample: Dict) -> List[str]:
        """通用渲染方法"""
        lines = []
        
        # 查找所有可能的ASCII字段
        ascii_fields = ['ascii', 'ascii_art', 'diagram', 'visual', 'display']
        
        for field in ascii_fields:
            if field in sample:
                lines.append(f"{field.title()}:")
                lines.append("")
                content = sample[field]
                if isinstance(content, list):
                    for line in content:
                        lines.append(line)
                else:
                    for line in str(content).split('\n'):
                        lines.append(line)
                break
        
        return lines


def process_dataset(input_path: str, output_dir: str, dataset_name: str):
    """
    处理一个数据集，将所有样本渲染为图片
    
    Args:
        input_path: 输入JSON文件路径
        output_dir: 输出目录
        dataset_name: 数据集名称
    """
    print(f"\n处理数据集: {dataset_name}")
    print(f"输入: {input_path}")
    
    # 读取数据集
    with open(input_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    
    print(f"样本数量: {len(dataset)}")
    
    # 创建输出目录
    images_dir = os.path.join(output_dir, dataset_name, 'images')
    os.makedirs(images_dir, exist_ok=True)
    
    # 初始化渲染器
    renderer = ASCIIRenderer()
    
    # 渲染每个样本
    new_dataset = []
    for i, sample in enumerate(dataset):
        sample_id = sample.get('id', f'sample_{i:03d}')
        
        try:
            # 渲染图片
            img = renderer.render_sample(sample)
            
            # 保存图片
            img_filename = f"{sample_id}.png"
            img_path = os.path.join(images_dir, img_filename)
            img.save(img_path)
            
            # 创建新的样本记录
            new_sample = sample.copy()
            new_sample['image_path'] = f"images/{img_filename}"
            new_dataset.append(new_sample)
            
            if (i + 1) % 50 == 0:
                print(f"  已处理: {i + 1}/{len(dataset)}")
        except Exception as e:
            print(f"  处理样本 {sample_id} 时出错: {e}")
            # 仍然添加到数据集，但没有图片
            new_sample = sample.copy()
            new_sample['image_path'] = None
            new_dataset.append(new_sample)
            continue
    
    # 保存新的数据集JSON
    output_json = os.path.join(output_dir, dataset_name, f"{dataset_name}_dataset.json")
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(new_dataset, f, indent=2, ensure_ascii=False)
    
    print(f"  完成! 图片保存到: {images_dir}")
    print(f"  数据集保存到: {output_json}")


def main():
    """主函数"""
    # 设置路径
    base_dir = "/home/ICML/ASCII-copy"
    data_dir = os.path.join(base_dir, "data")
    output_dir = os.path.join(base_dir, "data-enhanced")
    
    # 获取所有数据集
    datasets = [
        '3d_folding',
        'ascii_balance',
        'ascii_circuit',
        'ascii_data_analyst',
        'ascii_jigsaw',
        'ascii_mechanism',
        'ascii_ray_tracing',
        'maze_pathfinding',
        'tetris_logic'
    ]
    
    print("=" * 60)
    print("ASCII数据集图片渲染工具")
    print("=" * 60)
    
    # 处理每个数据集
    for dataset_name in datasets:
        input_path = os.path.join(data_dir, dataset_name, f"{dataset_name}_dataset.json")
        
        if not os.path.exists(input_path):
            print(f"\n跳过 {dataset_name}: 文件不存在")
            continue
        
        try:
            process_dataset(input_path, output_dir, dataset_name)
        except Exception as e:
            print(f"\n处理 {dataset_name} 时出错: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print("\n" + "=" * 60)
    print("全部完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()

