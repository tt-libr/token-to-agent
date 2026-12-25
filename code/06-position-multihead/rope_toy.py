"""06｜位置编码与多头注意力 配套代码（选读）：用小数字看 RoPE 怎么转

第 n 位的 token，Q 或 K 转 n × 15°（为了好算取的数）。
两根长度为 1 的箭头，打分（点积）只看它们差了多少度：
  第 2 位和第 3 位、第 102 位和第 103 位，都隔 1 位，打分一样；第 2 位和第 6 位隔 4 位，打分就变了。

安装：uv pip install numpy
运行：python code/06-position-multihead/rope_toy.py
"""
import numpy as np


def rotate(v, pos, deg=15):
    """RoPE 的核心：把 2 维向量绕原点转 pos × deg 度。"""
    a = np.radians(pos * deg)
    return np.array([v[0] * np.cos(a) - v[1] * np.sin(a),
                     v[0] * np.sin(a) + v[1] * np.cos(a)])


q = np.array([1.0, 0])      # 转之前，Q 和 K 指向同一个方向（内容上完全相关），长度都是 1
k = np.array([1.0, 0])

print("=== 不转：不管两个 token 在哪，打分都一样 ===")
print(f"打分 {q @ k:.2f}")

print("\n=== 按位置转（RoPE）===")
# 排在后面的 token 拿自己的 Q，去看前面 token 的 K
for k_pos, q_pos in [(2, 3), (102, 103), (2, 6)]:
    qq, kk = rotate(q, q_pos), rotate(k, k_pos)
    print(f"K 在第 {k_pos:>3} 位（转 {k_pos * 15 % 360:>3}°），Q 在第 {q_pos:>3} 位（转 {q_pos * 15 % 360:>3}°），"
          f"隔 {q_pos - k_pos} 位   打分 {qq @ kk:.2f}")
