"""04｜模型怎么"学" 配套代码（选读）：手写梯度下降 vs PyTorch

街角书店给顾客包书皮，按本数收钱：价钱 = 本数 × w。新来的店员不知道单价 w，只有 3 张收银记录。
  1. 手写梯度下降：用"挪一点点，看损失变多少"测坡度
  2. 同一件事交给 PyTorch：反向传播自动算梯度
  3. 两个参数的小例子：backward() 一次算出全部梯度

安装：uv pip install torch
运行：python code/04-learning/gradient_descent.py
"""
import torch

xs = [1, 2, 3]        # 包了几本
ys = [3, 6, 9]        # 收了多少钱（元），正确的单价是 3
LR = 0.05             # 学习率：每一步迈多大
STEPS = 6


def loss_fn(w):
    """损失：每条记录"算出来的钱"和"实际收的钱"差多少，平方后求平均（均方误差）。"""
    return sum((w * x - y) ** 2 for x, y in zip(xs, ys)) / len(xs)


# ===== 1. 手写梯度下降 =====
print("=== 1. 手写：w 从 1 出发 ===")
w = 1.0
for step in range(1, STEPS + 1):
    loss = loss_fn(w)                                     # ① 做题 + ② 判卷
    grad = (loss_fn(w + 0.0001) - loss) / 0.0001          # ③ 测坡度：w 挪一点点，看损失变多少
    new_w = w - LR * grad                                 # ④ 往下坡迈一步
    print(f"第 {step} 步  w = {w:.2f}  损失 = {loss:5.2f}  梯度 = {grad:6.2f}  →  新的 w = {new_w:.2f}")
    w = new_w
print(f"包 4 本收多少钱？{4 * w:.1f} 元（收银记录里没有 4 本）")

# ===== 2. 同一件事交给 PyTorch =====
print("\n=== 2. PyTorch：w 从 1 出发 ===")
x = torch.tensor(xs, dtype=torch.float32)
y = torch.tensor(ys, dtype=torch.float32)
w = torch.tensor(1.0, requires_grad=True)                 # requires_grad：告诉 PyTorch 这个数要算梯度
optimizer = torch.optim.SGD([w], lr=LR)                   # 优化器：就是"新 w = 旧 w − 学习率 × 梯度"
for step in range(1, STEPS + 1):
    optimizer.zero_grad()                                 # 清掉上一步的梯度
    loss = ((w * x - y) ** 2).mean()                      # ① 做题 + ② 判卷
    loss.backward()                                       # ③ 反向传播：自动算出梯度，存进 w.grad
    old_w, grad = w.item(), w.grad.item()
    optimizer.step()                                      # ④ 优化器按梯度修改 w
    print(f"第 {step} 步  w = {old_w:.2f}  损失 = {loss.item():5.2f}  梯度 = {grad:6.2f}  →  新的 w = {w.item():.2f}")

# ===== 3. 两个参数：backward() 一次算出全部梯度 =====
print("\n=== 3. 两个参数：x = 2，w1 = 3，w2 = 4，正确答案 30 ===")
w1 = torch.tensor(3.0, requires_grad=True)
w2 = torch.tensor(4.0, requires_grad=True)
h = 2 * w1                                                # 往前算：中间结果 h
out = h * w2                                              # 往前算：输出
loss = (out - 30) ** 2                                    # 损失
loss.backward()                                           # 往回算：一次算出 w1、w2 的梯度
print(f"往前算：h = {h.item():.0f}，输出 = {out.item():.0f}，损失 = {loss.item():.0f}")
print(f"往回算：w1 的梯度 = {w1.grad.item():.0f}，w2 的梯度 = {w2.grad.item():.0f}")
