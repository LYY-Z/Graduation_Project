"""Unitree Go2-W (wheel-legged) variant of the GRAM custom environment.

Not part of the original GRAM code. Robot description and reference settings come from robot_lab
(UNITREE_GO2W_CFG and config/wheeled/unitree_go2w/rough_env_cfg.py, Apache-2.0), copied read-only.

Differences from Go2:
  - 12 leg joints (position actions, GRAM ScaledDCMotor) + 4 wheel joints (velocity actions, ScaledDCMotor with Kp=0)
  - motor strength / motor fault cover 16 actuators; fault indices 0-11 legs, 12-15 wheels (group order)
  - context: mass 1 + friction 1 + leg joint bias 12 + motor strength 16 = 30 dims
"""

import os

import isaaclab.sim as sim_utils
import isaaclab_tasks.manager_based.locomotion.velocity.mdp as mdp
from isaaclab.assets.articulation import ArticulationCfg
from isaaclab.managers import SceneEntityCfg

from source.envs.envs_utils import (
    ScaledDCMotorCfg,
    ShiftScaleClampJointPositionActionCfg,
    reset_joints_train_by_name,
)

GO2W_URDF = os.environ.get(
    "GRAM_GO2W_URDF",
    "/path/to/ws/gram_innov/assets/go2w_description/urdf/go2w_description.urdf",
)
GO2W_USD_DIR = os.environ.get("GRAM_GO2W_USD_DIR", "/path/to/ws/gram_innov/assets/go2w_usd")

LEG_JOINTS = ".*_(hip|thigh|calf)_joint"
WHEEL_JOINTS = ".*_foot_joint"
NUM_ACTUATORS = 16  # 12 legs + 4 wheels


def make_go2w_articulation_cfg() -> ArticulationCfg:
    """Go2-W articulation (robot_lab UNITREE_GO2W_CFG), actuators are set by apply_go2w_overrides."""
    return ArticulationCfg(
        spawn=sim_utils.UrdfFileCfg(
            fix_base=False,
            merge_fixed_joints=True,
            replace_cylinders_with_capsules=False,
            asset_path=GO2W_URDF,
            usd_dir=GO2W_USD_DIR,
            activate_contact_sensors=True,
            rigid_props=sim_utils.RigidBodyPropertiesCfg(
                disable_gravity=False,
                retain_accelerations=False,
                linear_damping=0.0,
                angular_damping=0.0,
                max_linear_velocity=1000.0,
                max_angular_velocity=1000.0,
                max_depenetration_velocity=1.0,
            ),
            articulation_props=sim_utils.ArticulationRootPropertiesCfg(
                enabled_self_collisions=False, solver_position_iteration_count=4, solver_velocity_iteration_count=1
            ),
            joint_drive=sim_utils.UrdfConverterCfg.JointDriveCfg(
                gains=sim_utils.UrdfConverterCfg.JointDriveCfg.PDGainsCfg(stiffness=0, damping=0)
            ),
        ),
        init_state=ArticulationCfg.InitialStateCfg(
            pos=(0.0, 0.0, 0.45),
            joint_pos={
                ".*L_hip_joint": 0.0,
                ".*R_hip_joint": -0.0,
                "F.*_thigh_joint": 0.8,
                "R.*_thigh_joint": 0.8,
                ".*_calf_joint": -1.5,
                ".*_foot_joint": 0.0,
            },
            joint_vel={".*": 0.0},
        ),
        soft_joint_pos_limit_factor=0.9,
        actuators={},
    )


def apply_go2w_overrides(
    cfg,
    *,
    activate_self_collisions,
    motor_Kp,
    motor_Kd,
    motor_strength_mult_min,
    motor_strength_mult_max,
    motor_fault_indices,
    hip_scale_mult,
    action_mult_indices,
    action_mult_min,
    action_mult_max,
    action_mult_count,
    joint_bias_min,
    joint_bias_max,
    joint_pos_clamp,
    eval_mode,
):
    """Turn a configured GRAM Go2 env cfg into the Go2-W variant (called at the end of __post_init__)."""
    # robot + actuators
    cfg.scene.robot = make_go2w_articulation_cfg().replace(prim_path="{ENV_REGEX_NS}/Robot")
    if activate_self_collisions:
        cfg.scene.robot.spawn.articulation_props.enabled_self_collisions = True
    cfg.scene.robot.actuators = {
        "base_legs": ScaledDCMotorCfg(
            joint_names_expr=[".*_hip_joint", ".*_thigh_joint", ".*_calf_joint"],
            effort_limit=23.5,
            saturation_effort=23.5,
            velocity_limit=30.0,
            stiffness=motor_Kp,
            damping=motor_Kd,
            friction=0.0,
            motor_strength_mult_min=motor_strength_mult_min,
            motor_strength_mult_max=motor_strength_mult_max,
            motor_fault_indices=motor_fault_indices,
            fault_global_dim=NUM_ACTUATORS,
            fault_index_offset=0,
        ),
        # wheels: velocity control through damping only (robot_lab: stiffness 0, damping 0.5)
        "wheels": ScaledDCMotorCfg(
            joint_names_expr=[WHEEL_JOINTS],
            effort_limit=23.5,
            saturation_effort=23.5,
            velocity_limit=30.0,
            stiffness=0.0,
            damping=0.5,
            friction=0.0,
            motor_strength_mult_min=motor_strength_mult_min,
            motor_strength_mult_max=motor_strength_mult_max,
            motor_fault_indices=motor_fault_indices,
            fault_global_dim=NUM_ACTUATORS,
            fault_index_offset=12,
        ),
    }

    # actions: legs = GRAM position action (hip scale by joint name), wheels = velocity action
    cfg.actions.joint_pos = ShiftScaleClampJointPositionActionCfg(
        asset_name="robot",
        joint_names=[LEG_JOINTS],
        scale=0.25,
        use_default_offset=True,
        hip_scale_mult=hip_scale_mult,
        hip_by_name=True,
        action_mult_indices=action_mult_indices,
        action_mult_min=action_mult_min,
        action_mult_max=action_mult_max,
        action_mult_count=action_mult_count,
        joint_bias_min=joint_bias_min,
        joint_bias_max=joint_bias_max,
        joint_pos_clamp=joint_pos_clamp,
    )
    cfg.actions.joint_vel = mdp.JointVelocityActionCfg(
        asset_name="robot", joint_names=[WHEEL_JOINTS], scale=5.0, use_default_offset=True
    )

    # observations: joint positions of legs only (wheel angle is unbounded); joint velocities of all 16
    cfg.observations.policy.joint_pos.params = {"asset_cfg": SceneEntityCfg("robot", joint_names=[LEG_JOINTS])}

    # events: training reset with a 16-joint aware crouch pose; friction acts on wheels (".*foot" bodies)
    if not eval_mode and getattr(cfg.events, "reset_robot_joints", None) is not None:
        cfg.events.reset_robot_joints.func = reset_joints_train_by_name

    # rewards: no feet air time for wheels; leg-only joint acc / limits; Go2-W nominal height
    if getattr(cfg.rewards, "feet_air_time", None) is not None:
        cfg.rewards.feet_air_time = None
    if getattr(cfg.rewards, "dof_acc_l2", None) is not None:
        cfg.rewards.dof_acc_l2.params = {"asset_cfg": SceneEntityCfg("robot", joint_names=[LEG_JOINTS])}
    if getattr(cfg.rewards, "dof_pos_limits", None) is not None:
        cfg.rewards.dof_pos_limits.params = {"asset_cfg": SceneEntityCfg("robot", joint_names=[LEG_JOINTS])}
    if getattr(cfg.rewards, "base_height_l2", None) is not None:
        cfg.rewards.base_height_l2.params["target_height"] = 0.40
