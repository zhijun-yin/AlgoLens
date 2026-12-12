"""本地 C++ 实验启动器。Windows 程序界面，WSL 负责 Linux 编译与计时。"""
import os
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser

ROOT = Path(__file__).resolve().parent
TASKS = {
    '滑动窗口 · 21,324 组': ('window', 'window.cpp', 'scan.cpp', '每组 n k a1 … an，输出窗口最小值序列'),
    '字符串乘方 · 2,046 组': ('power', 'power.cpp', '', '每组一个字符串，输出最大完整重复次数'),
    '逆序对 · 3,279 组': ('inversions', 'inversions.cpp', '', '每组 n a1 … an，输出严格逆序对数'),
    '拓扑排序 · 572 组': ('topo', 'topo.cpp', '', '每组 n m u1 v1 … um vm，输出最小字典序拓扑序'),
    '排序 · 单组输入': ('', 'quick.cpp', 'heap.cpp', '无组数，输入 n a1 … an，升序输出所有元素'),
    '自定义 · Python 生成器': ('custom', 'sum.cpp', '', '生成器提供 SHAPES 和 make_case，可参考 sum_cases.py'),
}


def run_bench(config):
    task, inputs, adapter, sizes, repeats = config
    out = ROOT / 'out' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir(parents=True, exist_ok=False)
    # --exec 不再经 Linux shell 解释，避免反斜线、空格等路径字符被改写。
    prefix = ['wsl.exe', '-d', 'Ubuntu-24.04', '--exec'] if os.name == 'nt' else []
    options = {'cwd': ROOT, 'encoding':'utf8', 'errors':'replace',
               'creationflags': getattr(subprocess, 'CREATE_NO_WINDOW', 0)}

    def convert(path):
        path = Path(path).resolve(strict=True)
        if path.is_relative_to(ROOT):
            return './' + path.relative_to(ROOT).as_posix()
        if not prefix:
            return str(path)
        return subprocess.check_output(prefix + ['wslpath', '-a','-u', path.as_posix()], **options).strip()

    cmd = prefix + ['python3','benchmark.py', *map(convert, inputs)]
    if task == 'custom':
        cmd.extend(['--cases', convert(adapter)])
    elif task:
        cmd.extend(['--task', task])
    cmd.extend(['--repeat',str(repeats),'--sizes',*map(str,sizes),'--out',out.relative_to(ROOT).as_posix()])
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **options)
    (out / 'log.txt').write_text(proc.stdout, encoding='utf8')
    if not (out / 'index.html').is_file():
        raise RuntimeError(proc.stdout[-1200:] or '未生成报告，请检查 WSL 和编译环境。')
    return out / 'index.html', proc.returncode


class Studio:
    def __init__(self, root):
        self.root, self.pool = root, ThreadPoolExecutor(max_workers=1)
        self.busy = False
        self.result = None
        root.title('AlgoLens  ×  CounterLab')
        root.geometry('840x555')
        root.minsize(760, 520)
        root.protocol('WM_DELETE_WINDOW', self.close)
        panel = ttk.Frame(root, padding=24)
        panel.pack(fill='both', expand=True)
        panel.columnconfigure(1, weight=1)
        ttk.Label(panel, text='AlgoLens  ×  CounterLab', font=('Segoe UI',18,'bold'), foreground='#2845b9').grid(row=0,column=0,columnspan=3,sticky='w')
        ttk.Label(panel, text='先检查输出，再测量性能。仅运行本人信任的源文件和生成器。').grid(row=1,column=0,columnspan=3,sticky='w',pady=(5,18))
        self.task = ttk.Combobox(panel,values=list(TASKS),state='readonly')
        self.task.grid(row=2,column=1,sticky='ew',ipady=4)
        ttk.Label(panel,text='题型').grid(row=2,column=0,sticky='w')
        self.hint = ttk.Label(panel,foreground='#496080')
        self.hint.grid(row=3,column=1,columnspan=2,sticky='w',pady=(5,14))
        self.paths = [tk.StringVar() for _ in range(3)]
        for i, title in enumerate(('程序 A','程序 B（可选）','生成器')):
            ttk.Label(panel,text=title).grid(row=4+i,column=0,sticky='w',padx=(0,20))
            field=ttk.Entry(panel,textvariable=self.paths[i])
            field.grid(row=4+i,column=1,sticky='ew',ipady=4,pady=5)
            btn=ttk.Button(panel,text='浏览…',command=lambda i=i:self.browse(i))
            btn.grid(row=4+i,column=2,padx=(10,0))
            if i==2:
                self.adapter_controls=(field,btn)
        self.task.bind('<<ComboboxSelected>>',self.choose)
        self.task.current(0)
        self.choose()
        self.sizes=tk.StringVar(value='256 512 1024 2048 4096 8192')
        self.repeat=tk.StringVar(value='3')
        for i,(title,var) in enumerate((('规模 n',self.sizes),('每组重复',self.repeat))):
            ttk.Label(panel,text=title).grid(row=7+i,column=0,sticky='w')
            ttk.Entry(panel,textvariable=var).grid(row=7+i,column=1,sticky='ew',ipady=4,pady=5)
        actions=ttk.Frame(panel)
        actions.grid(row=9,column=0,columnspan=3,sticky='w',pady=15)
        self.run_button=ttk.Button(actions,text='开始实验',command=self.start)
        self.run_button.pack(side='left',ipady=6)
        self.open_button=ttk.Button(actions,text='打开本次结果',state='disabled',command=lambda:self.open(self.result))
        self.open_button.pack(side='left',padx=10,ipady=6)
        ttk.Button(actions,text='载入错误示例',command=self.example).pack(side='left',ipady=6)
        ttk.Button(actions,text='查看离线示例',command=lambda:self.open(ROOT/'index.html')).pack(side='left',padx=10,ipady=6)
        self.progress=ttk.Progressbar(panel,mode='indeterminate')
        self.progress.grid(row=10,column=0,columnspan=3,sticky='ew')
        self.status=ttk.Label(panel,text='就绪。每次实验单独保存在 out 目录。',wraplength=700)
        self.status.grid(row=11,column=0,columnspan=3,sticky='w',pady=10)

    @staticmethod
    def open(path):
        webbrowser.open(path.as_uri())

    def choose(self, event=None):
        task, first, second, desc = TASKS[self.task.get()]
        for var,name in zip(self.paths,(first,second,'sum_cases.py' if task=='custom' else '')):
            var.set(str(ROOT/'examples'/name) if name else '')
        self.hint.configure(text=('首行 T，每组一行。' if task and task!='custom' else '')+desc)
        for el in self.adapter_controls:
            el.configure(state='normal' if task=='custom' else 'disabled')

    def example(self):
        self.task.current(0)
        self.choose()
        self.paths[0].set(str(ROOT/'examples/late.cpp'))
        self.paths[1].set('')

    def browse(self,i):
        filename=filedialog.askopenfilename(filetypes=[('Python','*.py') if i==2 else ('C++','*.cpp')])
        if filename:
            self.paths[i].set(filename)

    def start(self):
        try:
            files=[x.get().strip() for x in self.paths[:2] if x.get().strip()]
            sizes=[int(n) for n in self.sizes.get().split()]
            repeats=int(self.repeat.get())
            if not files or len(sizes)<4 or sizes!=sorted(set(sizes)) or min(sizes)<2 or not 1<=repeats<=50:
                raise ValueError('请指定程序、至少 4 个严格递增且不小于 2 的规模、1 到 50 次重复。')
            config=TASKS[self.task.get()][0],files,self.paths[2].get(),sizes,repeats
        except ValueError as exc:
            messagebox.showerror('输入有误',str(exc))
            return
        self.busy=True
        self.open_button.configure(state='disabled')
        self.run_button.configure(state='disabled')
        self.progress.start(12)
        self.status.configure(text='已固定本次参数，正在编译、核对和计时。初次启动 WSL 可能需要几十秒。')
        job=self.pool.submit(run_bench,config)
        def poll():
            if not job.done():
                self.root.after(150,poll)
                return
            self.busy=False
            self.progress.stop()
            self.run_button.configure(state='normal')
            try:
                self.result,code=job.result()
            except Exception as exc:
                self.status.configure(text='运行失败，请检查程序和工具链。')
                messagebox.showerror('无法完成实验',str(exc))
                return
            self.open_button.configure(state='normal')
            self.status.configure(text=('发现错误，已保存复现材料。' if code else '完成测量。')+str(self.result))
            self.open(self.result)
        poll()

    def close(self):
        if self.busy:
            self.status.configure(text='请等待正在运行的实验完成。')
            return
        self.pool.shutdown(wait=False)
        self.root.destroy()


if __name__=='__main__':
    window=tk.Tk()
    Studio(window)
    window.mainloop()
