
# 一步一步看懂栈的变化——从反汇编一个简单的C程序出发（Linux内核分析实验一）


## 一、实验目的

通过反汇编一个简单的 C 程序，观察高级语言在 32 位 X86 机器上是如何落地的：函数调用是怎么发生的、参数怎么传、返回值怎么带回来、堆栈在每个时刻长什么样，进而回答一个问题——计算机是如何工作的。

## 二、实验环境

- VirtualBox 虚拟机，Ubuntu 22.04.3 LTS（宿主 64 位，程序按 32 位编译）
- gcc (Ubuntu 11.4.0)，`-m32`（需安装 gcc-multilib）
- gdb 12.1

## 三、实验代码与编译

按实验要求修改讲义中的数字以防雷同：`x + 3` 改为 `x + 13`，`f(8)` 改为 `f(42)`。

```c
// main.c
int g(int x)
{
    return x + 13;
}

int f(int x)
{
    return g(x);
}

int main(void)
{
    return f(42) + 1;
}
```

用 `gcc -S -o main.s main.c -m32` 生成 32 位汇编。编译后链接运行，`./main; echo $?` 输出 56（= 42+13+1），整条调用链工作正常：

****![在这里插入图片描述](https://i-blog.csdnimg.cn/direct/83347bdbc1734bbc97f2ec32dd9f04d6.png)


main.s 节选如下（删去了与栈分析无关的 `.cfi_*` 调试伪指令；另外每次 `pushl %ebp; movl %esp,%ebp` 之后都有 `call __x86.get_pc_thunk.ax` + `addl $_GLOBAL_OFFSET_TABLE_,%eax`，这是 Ubuntu 默认开启 PIC（位置无关代码）的固定搭档：call 进 thunk、thunk 用 `movl (%esp),%eax` 取出返回地址再 `ret` 回来，一压一弹，**对栈的净影响为零**，下面的分析直接跳过它们）：

```asm
g:
	pushl	%ebp
	movl	%esp, %ebp
	movl	8(%ebp), %eax
	addl	$13, %eax
	popl	%ebp
	ret

f:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	8(%ebp)
	call	g
	addl	$4, %esp
	leave
	ret

main:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	$42
	call	f
	addl	$4, %esp
	addl	$1, %eax
	leave
	ret
```

## 四、三个函数分别干了什么

先明确几条关键指令的语义，后面全靠它们：

| 指令 | 等价效果 | 作用 |
|---|---|---|
| `pushl src` | esp-=4; [esp]=src | 压栈（存旧ebp、压参数） |
| `popl dst` | dst=[esp]; esp+=4 | 出栈 |
| `movl %esp,%ebp` | ebp=esp | 立起新栈帧的“地基” |
| `call f` | esp-=4; [esp]=eip; eip=f | 压入返回地址再跳走 |
| `ret` | eip=[esp]; esp+=4 | 弹出返回地址跳回去 |
| `leave` | esp=ebp; popl %ebp | 拆掉自己的栈帧、恢复调用者的 |

- **g(x)**：建帧后用 `8(%ebp)` 取参数——`ebp` 指向保存的旧 ebp，`+4` 是返回地址，`+8` 正是第一个参数；加 13 后结果放 `eax`（32 位约定返回值放 eax），`popl %ebp; ret` 返回。
- **f(x)**：建帧后把 `8(%ebp)`（即 42）又压了一遍当作 g 的参数，`call g`；回来后 `addl $4,%esp` 把转压的参数作废；`leave; ret` 返回。f 全程没碰 eax，g 的返回值 55 就这样原样透传。
- **main**：`pushl $42`、`call f`、回来 `addl $1,%eax`、`leave; ret`。值得注意的是 main 也是被调用的——gdb 里能看到它的返回地址指向 C 运行库（`__libc_start_call_main`），说明栈在 main 执行前就存在了。

## 五、堆栈变化的完整过程（核心）

用 gdb 在 `*main`、`*f`、`*g` 三个函数入口（`*` 表示停在第一条指令，跳过 gdb 默认的“跳过函数序言”行为）下断点，抓到的真实现场：

![在这里插入图片描述](https://i-blog.csdnimg.cn/direct/679dc0f07e56469ca9e6f6585a1b6432.png)


> 说明：栈地址受地址随机化和环境变量影响，每次运行都不同，以自己一次完整运行为准；下面所有地址都取自上图这一次真实运行。

从 main 入口开始逐条指令跟踪（括号内为实测值）：

```
main 入口前   esp=0xffffda5c，栈顶是 0xf7d9e519 —— C 运行库压好的返回地址
pushl %ebp    esp→0xffffda58，调用者的 ebp(0xf7ffd020) 入栈
movl %esp,%ebp ebp=0xffffda58                  —— main 的栈帧立起来了
pushl $42     esp→0xffffda54，参数 42 入栈
call f        esp→0xffffda50，返回地址 0x565561d0 入栈，eip 跳到 f
── 进入 f ──
pushl %ebp    esp→0xffffda4c，保存 main 的 ebp(0xffffda58)
movl %esp,%ebp ebp=0xffffda4c                  —— f 的栈帧
pushl 8(%ebp) esp→0xffffda48，把参数 42 转压给 g
call g        esp→0xffffda44，返回地址 0x565561b7 入栈，eip 跳到 g
── 进入 g ──
pushl %ebp    esp→0xffffda40，保存 f 的 ebp(0xffffda4c)
movl %esp,%ebp ebp=0xffffda40                  —— g 的栈帧，栈到达最深处
movl 8(%ebp),%eax eax=[0xffffda48]=42
addl $13,%eax eax=55
popl %ebp     esp→0xffffda44，ebp 恢复为 f 的 0xffffda4c
ret           eip 回到 f，esp→0xffffda48
── 回到 f ──
addl $4,%esp  esp→0xffffda4c，作废转压的参数
leave         esp=ebp=0xffffda4c；pop 后 ebp=0xffffda58、esp=0xffffda50
ret           eip 回到 main，esp→0xffffda54
── 回到 main ──
addl $4,%esp  esp→0xffffda58
addl $1,%eax  eax=55+1=56                       —— 最终返回值
leave、ret    一路拆帧回到 C 运行库，进程退出码 56
```

g 栈帧建立后那一瞬间，整条调用链的栈是这样的（栈向低地址生长）：

```
     地址        内容            含义
0xffffda5c │ 0xf7d9e519 │ main 的返回地址（C 运行库）
0xffffda58 │ 0xf7ffd020 │ 保存的调用者的 ebp   ←── main 的 ebp 指这里
0xffffda54 │ 0x0000002a │ main 传给 f 的参数 42
0xffffda50 │ 0x565561d0 │ call f 压入的返回地址
0xffffda4c │ 0xffffda58 │ f 保存的 main 的 ebp ←── f 的 ebp 指这里
0xffffda48 │ 0x0000002a │ f 转压给 g 的参数 42
0xffffda44 │ 0x565561b7 │ call g 压入的返回地址
0xffffda40 │ 0xffffda4c │ g 保存的 f 的 ebp   ←── g 的 ebp/esp 指这里（栈最深处）
```

可以看得很清楚：**三个栈帧像地层一样叠着**，每一层只记三样东西——上一层的帧基址（ebp 链）、返回地址、参数。`ebp` 是每层帧的“门牌号”，顺着保存的旧 ebp 一路能爬回最外层，这也是调试器 backtrace 的原理。

## 六、总结：计算机是如何工作的

做完这个实验，我对“计算机是如何工作的”最大的感受是：CPU 其实只会一件极简单的事——**取指、执行**。它永远从 eip 指向的地址取一条指令，执行，然后指向下一条。看起来复杂的函数调用和返回，在机器层面不过是围绕 eip 和栈的几个约定动作：`call` 是“记住回头路再跳”，`ret` 是“沿原路回去”，`jmp` 是“不回头直接跳”。所谓函数嵌套调用，落到内存上就是一层层叠起来的栈帧；所谓 `return`，就是恢复上一层的 ebp、esp，把 eip 弹回调用处，返回值约定放在 eax 里带回去。

所以我的理解可以浓缩成一句话：**存储程序计算机在“取指—执行”的循环中运转，高级语言的一切结构最终都化作对 eip 的改写和对栈的记录**。顺序执行是 eip 自增着走，分支和循环是条件跳转改 eip，函数调用是 call/ret 配合栈保存现场。再往上，操作系统内核里的中断、异常、进程切换，本质上也只是把“保存现场—恢复现场”这套动作做得更系统而已。理解了单靠 eip+栈就能搭出整个函数调用世界，再去看内核代码时，很多“魔法”就都有迹可循了。

## 附：本实验完整命令

```bash
gcc -S -o main.s main.c -m32        # 生成 32 位汇编
gcc -g -o main main.c -m32          # 带调试信息编译链接
gdb -q -batch -ex "break *main" -ex "break *f" -ex "break *g" -ex run \
  -ex "info registers eip esp ebp" -ex "x/6wx $esp" \
  -ex continue -ex "info registers eip esp ebp" -ex "x/6wx $esp" \
  -ex continue -ex "info registers eip esp ebp" -ex "x/6wx $esp" \
  -ex "x/1dw $esp+4" -ex finish -ex "p/d $eax" ./main
```
