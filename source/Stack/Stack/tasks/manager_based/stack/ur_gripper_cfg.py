# ============================================================
# UR10 + Gripper 配置（Isaac Lab 工程规范版）
# ============================================================

import isaaclab.sim as sim_utils
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets.articulation import ArticulationCfg

# ============================================================
# UR_GRIPPER_CFG
# ============================================================
# 用途：
# - 定义 UR10 机械臂 + 夹爪的物理属性、初始状态、驱动器
# - 可直接在 Isaac Lab 场景中使用
# - 支持 RL 训练或演示
UR_GRIPPER_CFG = ArticulationCfg(

    # =========================================================
    # 1️⃣ 模型加载
    # =========================================================
    # USD 文件：机器人模型
    spawn=sim_utils.UsdFileCfg(
        usd_path="/home/lry/Reach/UR-with-gripper.usd",  # USD 路径，可替换为你的模型

        activate_contact_sensors=False,  # 是否激活接触传感器

        # -------------------------
        # 刚体属性
        # -------------------------
        rigid_props=sim_utils.RigidBodyPropertiesCfg(
            rigid_body_enabled=True,         # 刚体是否启用
            max_linear_velocity=1000.0,      # 最大线速度限制
            max_angular_velocity=1000.0,     # 最大角速度限制
            max_depenetration_velocity=5.0,  # 碰撞纠正速度限制
        ),

        # -------------------------
        # Articulation 根属性（物理求解器参数）
        # -------------------------
        articulation_props=sim_utils.ArticulationRootPropertiesCfg(
            enabled_self_collisions=True,        # 是否允许自身碰撞
            solver_position_iteration_count=8,   # 位置迭代次数（精度）
            solver_velocity_iteration_count=0,   # 速度迭代次数
        ),
    ),

    # =========================================================
    # 2️⃣ 初始状态
    # =========================================================
    init_state=sim_utils.ArticulationCfg.InitialStateCfg(
        joint_pos={
            # -------------------------
            # UR10 机械臂六关节初始姿态
            # -------------------------
            "shoulder_pan_joint": 0.0,
            "shoulder_lift_joint": -1.712,
            "elbow_joint": 1.712,
            "wrist_1_joint": 0.0,
            "wrist_2_joint": 0.0,
            "wrist_3_joint": 0.0,

            # -------------------------
            # 夹爪初始张开
            # -------------------------
            "finger_joint": 0.0,
        },
    ),

    # =========================================================
    # 3️⃣ 驱动器 / 控制器配置（核心）
    # =========================================================
    actuators={

        # -------------------------
        # 机械臂驱动器
        # -------------------------
        # 控制六个机械臂关节
        "arm": ImplicitActuatorCfg(
            joint_names_expr=[
                "shoulder_.*",  # 肩关节
                "elbow_joint",  # 肘关节
                "wrist_.*",     # 手腕关节
            ],
            effort_limit_sim=87.0,  # 最大力矩限制
            stiffness=800.0,        # 刚度，影响响应速度
            damping=40.0,           # 阻尼，减少振荡
        ),

        # -------------------------
        # 主夹爪驱动器
        # -------------------------
        # 夹爪的唯一主动驱动关节
        "gripper_drive": ImplicitActuatorCfg(
            joint_names_expr=["finger_joint"],  # 指定夹爪主关节
            effort_limit_sim=10.0,             # 最大力矩
            velocity_limit_sim=1.0,            # 最大速度
            stiffness=10.0,                     # 刚度必须小，否则抓东西会弹飞
            damping=0.1,                        # 阻尼
        ),

        # -------------------------
        # 被动/联动夹爪关节
        # -------------------------
        # 如果 USD 模型中有多个 finger joint
        # 被动关节不参与主动控制
        "gripper_passive": ImplicitActuatorCfg(
            joint_names_expr=[".*finger.*"],
            stiffness=0.0,  # 不施加刚度
            damping=0.0,    # 不施加阻尼
        ),
    },
)