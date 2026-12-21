# 量子回路と小さな言語

Community GROVE「工学史から追うプログラミング言語設計」 — 元田 浩太郎

```sh
uv run --python 3.12 --with qiskit==2.6.3 python grove.py
uv run --python 3.12 --with qiskit==2.6.3 python -m unittest
uv run --python 3.12 --with qiskit==2.6.3 python grove.py copy.grove
```

ローカルの理想シミュレーションです。bell.groveでは000と101がほぼ半々になります。配線と初期配置を変えて、必要なCX命令数を比較できます。最後の例では自作言語の検査がcopyを拒否し、終了コード2で止まります。実機やクラウドの登録は不要です。

## 手元で試す

参加者の方は自由にダウンロードして実行してください。GitHub の Code → Download ZIP で展開するか、次のコマンドで取得し、このフォルダで上記の手順を実行します。

```sh
git clone https://github.com/KotaroMotoda/grove-quantum.git
cd grove-quantum
```

記載のシェルコマンドは macOS・Linux・Windows の WSL 用です。Python の実験では [uv](https://docs.astral.sh/uv/) を使うと依存パッケージを一時環境に用意できます。
