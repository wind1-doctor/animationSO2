import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.colors import LogNorm
from matplotlib.widgets import Slider

# ----------------------------- 参数设置 -----------------------------
Q = 100.0          # 源强 (g/s)
u = 3.0            # 平均风速 (m/s)
H = 50.0           # 有效源高 (m)

# 扩散参数系数 (D类稳定度)
a, b = 0.08, 0.85
c, d = 0.06, 0.75

# 计算区域范围
x_max = 200.0
y_min, y_max = -100.0, 100.0
z_min, z_max = 0.0, 100.0

# 网格步长
step_x = 5.0
step_y = 4.0
step_z = 2.5

# 生成网格坐标
x = np.arange(0, x_max + step_x, step_x)
y = np.arange(y_min, y_max + step_y, step_y)
z = np.arange(z_min, z_max + step_z, step_z)
X, Y, Z = np.meshgrid(x, y, z, indexing='ij')

# 计算扩散参数和全部浓度
sigma_y = a * X**b
sigma_z = c * X**d

def gaussian_plume(x, y, z, Q, u, H, sigma_y, sigma_z):
    sigma_y = np.maximum(sigma_y, 1e-6)
    sigma_z = np.maximum(sigma_z, 1e-6)
    exp_y = np.exp(-y**2 / (2 * sigma_y**2))
    exp_z1 = np.exp(-(z - H)**2 / (2 * sigma_z**2))
    exp_z2 = np.exp(-(z + H)**2 / (2 * sigma_z**2))
    C = (Q / (2 * np.pi * u * sigma_y * sigma_z)) * exp_y * (exp_z1 + exp_z2)
    return C

C = gaussian_plume(X, Y, Z, Q, u, H, sigma_y, sigma_z)
threshold = 0.00   # 仅显示浓度大于此阈值的点

# 动画时间参数
max_time = x_max / u            # 烟羽前沿到达x_max所需时间 (s)
t_min, t_max = 0, max_time

# ----------------------------- 图形初始化 -----------------------------
fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection='3d')
plt.subplots_adjust(bottom=0.15)   # 为滑块留出空间

# 固定元素：烟囱
ax.bar3d(x=0, y=0, z=0, dx=5, dy=5, dz=H, color='red', alpha=0.6, shade=True)
ax.text(0, 0, H+2, 'chimney', color='red', fontsize=10)

# 坐标轴设置
ax.set_xlabel('X (m) - Wind direction', fontsize=12)
ax.set_ylabel('Y (m) - Crosswind', fontsize=12)
ax.set_zlabel('Z (m) - Height', fontsize=12)
ax.set_title('SO₂ Dispersion (Time Slider Control)', fontsize=14)
ax.set_xlim(0, x_max)
ax.set_ylim(y_min, y_max)
ax.set_zlim(z_min, z_max)

# 初始时间 t=0，烟羽尚未扩散，显示空图（只有烟囱）
current_max_x = 0.0
mask_time = (X <= current_max_x)
mask = (C > threshold) & mask_time

# 初始散点图（空）
sc = ax.scatter(X[mask], Y[mask], Z[mask],
                c=C[mask], cmap='hot', norm=LogNorm(),
                s=10, alpha=0.8, edgecolors='none')
cbar = fig.colorbar(sc, ax=ax, shrink=0.5, aspect=15, pad=0.1)
cbar.set_label('Concentration (g/m³)', fontsize=10)

# 显示时间文本
time_text = ax.text2D(0.05, 0.95, f'Time: {0:.1f} s', transform=ax.transAxes, fontsize=12, color='black')

# ----------------------------- 滑块控制 -----------------------------
ax_slider = plt.axes([0.2, 0.05, 0.6, 0.03])
slider = Slider(ax_slider, 'Time (s)', t_min, t_max, valinit=0, valfmt='%.1f s')

def update_time(val):
    global sc, cbar   # 声明要修改全局变量
    t = slider.val
    current_max_x = u * t
    
    # 生成新的掩码
    mask_time = (X <= current_max_x)
    mask = (C > threshold) & mask_time
    
    # 移除旧的散点图
    sc.remove()
    # 创建新的散点图
    sc = ax.scatter(X[mask], Y[mask], Z[mask],
                    c=C[mask], cmap='hot', norm=LogNorm(),
                    s=10, alpha=0.8, edgecolors='none')
    
    # 更新颜色条的数据映射
    cbar.update_normal(sc)
    # 更新时间文本
    time_text.set_text(f'Time: {t:.1f} s (X_max = {current_max_x:.1f} m)')
    
    fig.canvas.draw_idle()

slider.on_changed(update_time)

plt.show()