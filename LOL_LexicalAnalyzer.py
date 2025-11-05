def openedCorrectly():
    while True:
        prompt = input("")
        if prompt.startswith("HAI"):
            parts = prompt.split()
            
            # parts contains HAI and the number, check if the number is <number><.><number>
            if len(parts) == 2 and parts[1].replace('.', '', 1).isdigit():
                print(f"[SYSTEM]: LOLCODE version {parts[1]} detected. Starting program...\n")
                return True
            else:
                print("[ERROR]: Invalid or missing version number after HAI. Example: HAI 1.2")

        else:
            print("[ERROR] Unknown command. Program must start with 'HAI <verNum>'")





def main():
    # wait for HAI to open program, starts only when it's used (as longas may HAI and number, ok magstart)
    started = openedCorrectly()


    while True:
        cmd = input("[SYSTEM]: ")
        print(cmd)

        if cmd == ("K THX BYE"):
            break




if __name__ == "__main__":
    main()
