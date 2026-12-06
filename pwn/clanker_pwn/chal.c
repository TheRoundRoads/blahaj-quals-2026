// gcc chal.c -Wl,-rpath=. -Wl,--disable-new-dtags -Wl,--dynamic-linker,./ld-linux-x86-64.so.2 -Wl,-z,relro,-z,now -pie -fstack-protector-all -o chal

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <stdint.h>

#define MAX_PROMPTS 16
#define MOVE_LIMIT 0x3000

typedef struct {
    char *data;
    size_t size;
} Prompt;

static Prompt notes[MAX_PROMPTS];

int tokens = 0;
static char *flag;

static char flag_src[] = "bctf{FAKE_FLAG}";

static void init_region(void) {
    flag = mmap(0x13370000UL, 0x1000,
                  PROT_READ | PROT_WRITE,
                  MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE,
                  -1, 0);

    memcpy(flag, flag_src, sizeof(flag_src));
    explicit_bzero(flag_src, sizeof(flag_src));
}

static int read_int(void) {
    char buf[32];
    if (!fgets(buf, sizeof(buf), stdin))
        exit(0);
    return atoi(buf);
}

static void create_prompt(void) {
    int i;
    for (i = 0; i < MAX_PROMPTS; i++)
        if (!notes[i].data)
            break;

    if (i == MAX_PROMPTS) {
        puts("No free slots.");
        return;
    }

    printf("Size: ");
    int size = read_int();

    if (size <= 0 || size > 0x1000) {
        puts("Invalid size.");
        return;
    }

    notes[i].data = malloc((size_t)size);

    if (!notes[i].data) {
        puts("Allocation failed.");
        return;
    }

    notes[i].size = (size_t)size;
    memset(notes[i].data, 0, notes[i].size);

    printf("Prompt ID: %d\n", i);
}

static void edit_prompt(void) {
    printf("Prompt ID: ");
    int id = read_int();

    if (id < 0 || id >= MAX_PROMPTS || !notes[id].data) {
        puts("Invalid prompt.");
        return;
    }

    printf("Cursor offset (+/- decimal): ");
    int offset = read_int();

    if (offset < -MOVE_LIMIT || offset > MOVE_LIMIT) {
        puts("Cursor movement too large.");
        return;
    }

    printf("Length: ");
    int len = read_int();

    if (len < 0 || len > 0x100) {
        puts("Invalid length.");
        return;
    }

    unsigned char *cursor = (unsigned char *)notes[id].data + offset;

    printf("Data: ");

    if (fread(cursor, 1, (size_t)len, stdin) != (size_t)len) {
        puts("Read failed.");
        exit(1);
    }

    puts("\nSaved.");
}

static void delete_prompt(void) {
    printf("Prompt ID: ");
    int id = read_int();

    if (id < 0 || id >= MAX_PROMPTS || !notes[id].data) {
        puts("Invalid prompt.");
        return;
    }

    free(notes[id].data);
    notes[id].data = NULL;
    notes[id].size = 0;

    puts("Deleted.");
}

static void check_tokens(void) {
    if(tokens >= 1000000){
        printf("Your token budget is sufficient! Flag: %s\n", flag);
    } else {
        printf("You have insufficient tokens.\n");
        exit(0);
    }
}

static void menu(void) {
    puts("\n=== PromptDB ===");
    puts("1. Create Prompt");
    puts("2. Edit Prompt");
    puts("3. Delete Prompt");
    puts("4. Check Tokens");
    puts("5. Exit");
    printf("> ");
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);

    init_region();
    puts("                                                        \n mmmmm                                m    mmmm   mmmmm \n #   \"#  m mm   mmm   mmmmm  mmmm   mm#mm  #   \"m #    #\n #mmm#\"  #\"  \" #\" \"#  # # #  #\" \"#    #    #    # #mmmm\"\n #       #     #   #  # # #  #   #    #    #    # #    #\n #       #     \"#m#\"  # # #  ##m#\"    \"mm  #mmm\"  #mmmm\"\n                             #                          \n                             \"                          \n");
    printf("Welcome to PromptDB! Write and edit your best AI prompt engineering prompts! Showcase your epic prompting skills and win tokens and flags!\n\nLook at what our models have to say about this software:\nChatGPT: Clank Clank. I am a robot.\nClaude: Would you like me to write some prompts for you?\n\nServer time: ");
    system("date");
    printf("Tokens are located at: %p\n", &tokens);
    while (1) {
        menu();

        switch (read_int()) {
        case 1:
            create_prompt();
            break;
        case 2:
            edit_prompt();
            break;
        case 3:
            delete_prompt();
            break;
        case 4:
            check_tokens();
            break;
        case 5:
            return 0;
        default:
            puts("Invalid choice.");
            break;
        }
    }
}
