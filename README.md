[Conect to my Linkdin](https://www.linkedin.com/in/akash-akhade-872721260/)
# ROS 2 Projects — Turtlesim "Catch Them All"

A ROS 2 workspace I built while learning ROS 2. It is written in both **Python (`rclpy`)** and **C++ (`rclcpp`)**. The main project is **Turtlesim "Catch Them All"**: a turtle that a controller drives on its own to chase and catch turtles that keep appearing at random spots on the screen. The other packages are smaller exercises, each covering one core ROS 2 concept.

[Connect with me on LinkedIn](https://www.linkedin.com/in/akash-akhade-872721260/)

---

## Main project: Turtlesim "Catch Them All"

```
                       /spawn, /kill (services)
        ┌──────────────────────────────────────────────┐
        │                                              ▼
┌────────────────┐   alive_turtles (TurtleArray)   ┌──────────────┐
│ turtle_spawner │ ──────────────────────────────▶ │              │
│                │                                 │  turtlesim   │
│                │ ◀── catch_turtle (CatchTurtle) ─│    _node     │
└────────────────┘            │                    │              │
                              │                    └──────────────┘
                    ┌───────────────────┐   /turtle1/cmd_vel ▲  │ /turtle1/pose
                    │ turtle_controller │ ───────────────────┘  │
                    │                   │ ◀─────────────────────┘
                    └───────────────────┘
```

### How it works

**`turtle_spawner`**
- Calls turtlesim's `/spawn` service on a timer to create a turtle at a random position and heading.
- Keeps the list of turtles still alive and publishes it on the `alive_turtles` topic as a custom `TurtleArray` message.
- Offers a `catch_turtle` service. When it is called, the spawner calls `/kill` to remove that turtle and publishes the updated list.

**`turtle_controller`**
- Subscribes to `/turtle1/pose` (the main turtle's position) and to `alive_turtles`.
- Chooses a target: the **closest** turtle, or the first turtle in the list, depending on the `catch_closest_turtle_first` parameter.
- Runs a **proportional (P) controller** at 100 Hz and publishes `Twist` commands on `/turtle1/cmd_vel`:
  - linear speed = `2 × distance_to_target`
  - angular speed = `6 × heading_error`, with the error wrapped to `[-π, π]`
- When the turtle gets within 0.5 units of its target, it calls `catch_turtle` and moves on to the next target.

Both nodes exist in Python (`turtlesim_catch_them_all`) and in C++ (`turtlesim_project_cpp`), and the two versions behave the same.

### Parameters (`my_robot_bringup/config/catch_them_all_config.yaml`)

| Node | Parameter | Default | Description |
|---|---|---|---|
| `turtle_controller` | `catch_closest_turtle_first` | `True` | Chase the nearest turtle (`True`) or the oldest one (`False`) |
| `turtle_spawner` | `turtle_name_prefix` | `"my_turtle"` | Prefix used to name spawned turtles |
| `turtle_spawner` | `spawn_frequency` | `1.5` | Turtles spawned per second |

---

## Repository structure

```
final_project_step6/
├── turtlesim_catch_them_all/   # Main project: Python nodes (controller, spawner)
├── turtlesim_project_cpp/      # Main project: C++ nodes (controller, spawner)
├── my_robot_interfaces/        # Custom .msg and .srv definitions
├── my_robot_bringup/           # Launch files (XML and Python) and YAML configs
├── my_py_pkg/                  # Practice nodes in Python
└── my_cpp_pkg/                 # The same practice nodes in C++
```

### Custom interfaces (`my_robot_interfaces`)

| Type | Name | Fields |
|---|---|---|
| msg | `Turtle` | `string name`, `float64 x, y, theta` |
| msg | `TurtleArray` | `Turtle[] turtles` |
| msg | `HardwareStatus` | `float64 temperature`, `bool are_motors_ready`, `string debug_message` |
| msg | `LedStateArray` | `int64[] led_states` |
| srv | `CatchTurtle` | `string name` → `bool success` |
| srv | `SetLed` | `int64 led_number, state` → `bool success` |
| srv | `ComputeRectangleArea` | `float64 length, width` → `float64 area` |

### Practice nodes (`my_py_pkg` / `my_cpp_pkg`)

Each node is written twice, once in Python and once in C++, under the same executable name. The only difference is the first node, which is `py_node` in Python and `cpp_node` in C++.

| Executable | Concept | Description |
|---|---|---|
| `py_node` / `cpp_node` | Nodes and timers | A minimal first node |
| `robot_news_station` → `smartphone` | Publisher / subscriber | Publishes `String` news on `robot_news`, and the smartphone node receives it |
| `number_publisher` → `number_counter` | Topics and services | Publishes numbers on `number`; the counter adds them up, publishes the total on `number_count`, and offers a service to reset it |
| `add_two_ints_server` / `add_two_ints_client` | Services | `AddTwoInts` server and client, in object-oriented and non-OOP versions |
| `hw_status_publisher` | Custom messages | Publishes `HardwareStatus` on `hardware_status` |
| `battery` → `led_panel` | Services and state machine | The battery switches between full (4 s) and empty (6 s) and calls `set_led` to turn an LED on or off on the LED panel, which publishes `led_panel_state` |

### Launch files (`my_robot_bringup/launch`)

| Launch file | What it starts |
|---|---|
| `turtlesim_catch_them_all.launch.xml` | turtlesim, controller and spawner, loaded with the YAML config |
| `number_app.launch.xml` / `.launch.py` | Number publisher and counter, with a namespace (`/abc`), topic remapping and parameters |
| `number_app_from_python.launch.xml` | The number app, started from XML by including the Python launch file |
| `radio.launch.xml` | Five `robot_news_station` instances (Giskard, BB8, Daneel, Jander, C3PO) and one smartphone |

---

## Getting started

### Prerequisites
- Ubuntu with **ROS 2** installed (Humble or newer)
- `colcon` and the `turtlesim` package:
  ```bash
  sudo apt install python3-colcon-common-extensions ros-$ROS_DISTRO-turtlesim
  ```

### Build

```bash
source /opt/ros/$ROS_DISTRO/setup.bash
```

```bash
git clone https://github.com/akashakhade/-Akash-ROS-2-Projects..git
```

```bash
cd -Akash-ROS-2-Projects./final_project_step6
```

```bash
colcon build
```

```bash
source install/setup.bash
```

### Run "Catch Them All"

```bash
ros2 launch my_robot_bringup turtlesim_catch_them_all.launch.xml
```

To run the C++ nodes instead of the Python ones, swap the commented `<node>` lines in `turtlesim_catch_them_all.launch.xml`.

### Run other demos

```bash
ros2 launch my_robot_bringup number_app.launch.xml
```

```bash
ros2 launch my_robot_bringup radio.launch.xml
```

```bash
ros2 run my_py_pkg add_two_ints_server
```

```bash
ros2 run my_cpp_pkg add_two_ints_client
```

### Useful inspection commands

```bash
ros2 topic echo /alive_turtles
```

```bash
ros2 service call /catch_turtle my_robot_interfaces/srv/CatchTurtle "{name: 'my_turtle1'}"
```

```bash
rqt_graph
```

---

## ROS 2 concepts covered

- Nodes in Python and C++ (`rclpy` / `rclcpp`), written in an object-oriented style
- Topics: publishers and subscribers
- Services: servers and asynchronous clients with callbacks
- Custom message and service interfaces
- Parameters, loaded from YAML config files
- Launch files in XML and Python, with namespaces and remapping
- Closed-loop control: a P-controller that steers a robot to a target
