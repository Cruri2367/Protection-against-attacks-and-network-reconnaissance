BACKLOG = 5


def simulate(syn_cookies):
    pending = 0

    print("\nSYN cookies:", "ON" if syn_cookies else "OFF")

    # Модель незавершённых соединений
    for i in range(BACKLOG):
        if not syn_cookies:
            pending += 1

        print(
            f"Connection {i + 1}: "
            f"queue {pending}/{BACKLOG}"
        )

    print("Normal client arrives...")

    if pending >= BACKLOG and not syn_cookies:
        print("Connection refused in model")
    else:
        print("Connection established")

    print(f"Pending connections: {pending}/{BACKLOG}")


simulate(False)
simulate(True)