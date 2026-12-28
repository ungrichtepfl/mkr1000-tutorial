#include <stdint.h>

#define MHZ(x) ((x) * 1000000u)

#define REG(start, x, type) (*(volatile type *)((start) + (x)))
#define REG32(start, x) REG(start, x, uint32_t)
#define REG8(start, x) REG(start, x, uint8_t)

#define SYSCTRL (0x40000800u)
#define SYSCTRL_REG(x) REG32(SYSCTRL, x)

#define OSC8M SYSCTRL_REG(0x20u)
#define OSC8M_PRESC_VALUE (0x3u) // prescaled by 8
#define OSC8M_MAX_HZ MHZ(8u)
#define OSC8M_CONFIGURED_HZ (OSC8M_MAX_HZ >> OSC8M_PRESC_VALUE)

_Static_assert(OSC8M_PRESC_VALUE <= 3u, "OSC8M PRESC has only 2 bits");

#define DSU (0x41002000u)
#define DSU_REG(x) REG32(DSU, x)

#define DSU_DID DSU_REG(0x18u)

#define PM (0x40000400u)
#define PM_REG8(x) REG8(PM, x)
#define PM_REG32(x) REG32(PM, x)

#define PM_SLEEP PM_REG8(0x01u)
#define PM_CPUSEL PM_REG8(0x08u)
#define PM_APBASEL PM_REG8(0x09u)
#define PM_APBBSEL PM_REG8(0x0Au)
#define PM_APBCSEL PM_REG8(0x0Bu)

#define PM_AHBMASK PM_REG32(0x14u)
#define PM_APBAMASK PM_REG32(0x18u)
#define PM_APBBMASK PM_REG32(0x1Cu)
#define PM_APBCMASK PM_REG32(0x20u)

#define PM_INTENCLR PM_REG8(0x34u)
#define PM_INTENSET PM_REG8(0x35u)
#define PM_INTFLAG PM_REG8(0x36u)
#define PM_RCAUSE PM_REG8(0x38u)

#define PORT (0x41004400u)
#define PORT_REG(x) REG32(PORT, x)
#define PORT_REG8(x) REG8(PORT, x)

#define PA_ADDRESS_START (0x00u)
#define PB_ADDRESS_START (0x80u)
#define PA(x) PORT_REG(PA_ADDRESS_START + (x))
#define PA8(x) PORT_REG8(PA_ADDRESS_START + (x))
#define PB(x) PORT_REG(PB_ADDRESS_START + (x))
#define PB8(x) PORT_REG8(PB_ADDRESS_START + (x))

#define PORT_DIR (0x00u)
#define PORT_DIRCLR (0x04u)
#define PORT_DIRSET (0x08u)
#define PORT_DIRTGL (0x0Cu)

#define PORT_OUT (0x10u)
#define PORT_OUTCLR (0x14u)
#define PORT_OUTSET (0x18u)
#define PORT_OUTTGL (0x1Cu)

#define PORT_IN (0x20u)
#define PORT_CTRL (0x24u)
#define PORT_WRCONFIG (0x28u)

#define PORT_PMUX(x) (0x30u + (x) * 0x01u)
#define PORT_PINCFG(x) (0x40u + (x) * 0x01u)

#define PA_DIR PA(PORT_DIR)
#define PA_DIRCLR PA(PORT_DIRCLR)
#define PA_DIRSET PA(PORT_DIRSET)
#define PA_DIRTGL PA(PORT_DIRTGL)

#define PA_OUT PA(PORT_OUT)
#define PA_OUTCLR PA(PORT_OUTCLR)
#define PA_OUTSET PA(PORT_OUTSET)
#define PA_OUTTGL PA(PORT_OUTTGL)

#define PA_IN PA(PORT_IN)
#define PA_CTRL PA(PORT_CTRL)
#define PA_WRCONFIG PA(PORT_WRCONFIG)

#define PA_PMUX(x) PA8(PORT_PMUX(x))
#define PA_PINCFG(x) PA8(PORT_PINCFG(x))

#define PB_DIR PB(PORT_DIR)
#define PB_DIRCLR PB(PORT_DIRCLR)
#define PB_DIRSET PB(PORT_DIRSET)
#define PB_DIRTGL PB(PORT_DIRTGL)

#define PB_OUT PB(PORT_OUT)
#define PB_OUTCLR PB(PORT_OUTCLR)
#define PB_OUTSET PB(PORT_OUTSET)
#define PB_OUTTGL PB(PORT_OUTTGL)

#define PB_IN PB(PORT_IN)
#define PB_CTRL PB(PORT_CTRL)
#define PB_WRCONFIG PB(PORT_WRCONFIG)

#define PB_PMUX(x) PB8(PORT_PMUX(x))
#define PB_PINCFG(x) PB8(PORT_PINCFG(x))

#define SET_PA_OUT(x) (PA_DIRSET = (1u << x))
#define SET_PA_HIGH(x) (PA_OUTSET = (1u << x))
#define SET_PA_LOW(x) (PA_OUTCLR = (1u << x))
#define SET_PA_TGL(x) (PA_OUTTGL = (1u << x))

#define SET_PB_OUT(x) (PB_DIRSET = (1u << x))
#define SET_PB_HIGH(x) (PB_OUTSET = (1u << x))
#define SET_PB_LOW(x) (PB_OUTCLR = (1u << x))
#define SET_PB_TGL(x) (PB_OUTTGL = (1u << x))

#define GREEN_LED_PORT (20u)

#define GREEN_LED_ON SET_PA_HIGH(GREEN_LED_PORT)
#define GREEN_LED_OFF SET_PA_LOW(GREEN_LED_PORT)
#define GREEN_LED_TOGGLE SET_PA_TGL(GREEN_LED_PORT)

#define SYSTICK (0xE000E000u)
#define SYSTICK_REG32(x) REG32(SYSTICK, x)

#define SYST_CSR SYSTICK_REG32(0x10u)
#define SYST_RVR SYSTICK_REG32(0x14u)
#define SYST_CVR SYSTICK_REG32(0x18u)
#define SYST_CALIB SYSTICK_REG32(0x1Cu)

#define SYSTICK_MIN (0x00000001u)
#define SYSTICK_MAX (0x00FFFFFFu)

static void trigger_systick_exception_every_ms(uint32_t ms) {
  if (ms == 0)
    return;

  const uint32_t cpu_presc = PM_CPUSEL & 0x7u;
  // OSC8M feeds the CPU clock
  uint32_t value = ((OSC8M_CONFIGURED_HZ / 1000u * ms) >> cpu_presc) -
                   1u; // -1u because it counts N-1 to 0 = N ticks
  if (value > SYSTICK_MAX)
    value = SYSTICK_MAX;
  if (value < SYSTICK_MIN)
    value = SYSTICK_MIN;

  SYST_RVR = (SYST_RVR & ~SYSTICK_MAX) | value; // Set the reload register
  SYST_CVR = (SYST_CVR & ~SYSTICK_MAX); // Set the current value register to 0;
  SYST_CSR |= (1u << 1);                // Enable Systick Exception
}

static void enable_systick(void) {
  SYST_CSR = 0;
  SYST_CSR |= (1u << 0); // Enable Counter
  SYST_CSR |= (1u << 2); // Select CLK_CPU
}

static void init_osc8m(void) {
  OSC8M = (OSC8M & ~(3u << 8u)) | (OSC8M_PRESC_VALUE << 8u);
}

void SysTick_Handler(void) { GREEN_LED_TOGGLE; }

int main(void) {
  init_osc8m();

  uint32_t did = DSU_DID;
  uint32_t revision = (did >> 8u) & 0xFu;

  enable_systick();
  trigger_systick_exception_every_ms(500);
  SET_PA_OUT(GREEN_LED_PORT);

  for (;;) {
  }
}
