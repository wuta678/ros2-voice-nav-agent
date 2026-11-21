import rclpy, time
from std_msgs.msg import String

rclpy.init()
n = rclpy.create_node("dry_pub_empty")
p = n.create_publisher(String, "/voice_text", 10)
time.sleep(1.5)
p.publish(String(data=""))
time.sleep(1.0)
n.destroy_node()
rclpy.shutdown()
print("published empty")