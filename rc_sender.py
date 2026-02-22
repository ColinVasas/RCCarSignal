import socket
import time
import pygame

DEST_IP = "127.0.0.1"
DEST_PORT = 9999
SEND_HZ = 60.0

MAX_SPEED_KPH = 60.0
ACCEL_KPH_PER_S = 30.0   # accel at full throttle
DRAG_KPH_PER_S = 10.0    # coasting decay
BRAKE_KPH_PER_S = 45.0   # braking strength

def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x

def normalize_axis(v: float) -> float:
    """
    Many pygame controller axes are in [-1..1].
    Convert to [0..1] so -1 => 0 (released), +1 => 1 (fully pressed).
    """
    return (v + 1.0) * 0.5

def main():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        raise RuntimeError("No controller detected.")

    js = pygame.joystick.Joystick(0)
    js.init()
    print(f"Controller: {js.get_name()}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    speed_kph = 0.0
    seq = 0
    dt = 1.0 / SEND_HZ
    last = time.perf_counter()

    print(f"Sending UDP to {DEST_IP}:{DEST_PORT} at ~{SEND_HZ:.0f} Hz")
    print("Use RT for throttle, LT for brake, press B to quit (or Ctrl+C)")

    try:
        while True:
            pygame.event.pump()

            lt_axis = 4
            rt_axis = 5

            lt_raw = js.get_axis(lt_axis)
            rt_raw = js.get_axis(rt_axis)

            # if lt_raw is None:
            #     lt_raw = -1.0
            # if rt_raw is None:
            #     rt_raw = -1.0

            brake = normalize_axis(lt_raw)
            throttle = normalize_axis(rt_raw)

            if js.get_numbuttons() > 1 and js.get_button(1):
                break

            now = time.perf_counter()
            step = now - last
            last = now

            speed_kph += (ACCEL_KPH_PER_S * throttle) * step
            speed_kph -= (DRAG_KPH_PER_S) * step
            speed_kph -= (BRAKE_KPH_PER_S * brake) * step
            speed_kph = clamp(speed_kph, 0.0, MAX_SPEED_KPH)

            seq += 1
            payload = f"{seq},{time.time():.6f},{speed_kph:.3f},{throttle:.3f},{brake:.3f}".encode("utf-8")
            sock.sendto(payload, (DEST_IP, DEST_PORT))

            print(f"thr={throttle:.2f} brk={brake:.2f} spd={speed_kph:5.1f}    ", end="\r")

            time.sleep(dt)

    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
        pygame.joystick.quit()
        pygame.quit()


if __name__ == "__main__":
    main()