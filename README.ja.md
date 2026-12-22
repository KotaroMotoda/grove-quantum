# 量子回路と小さな言語

[English](README.md) · 日本語の実行ガイド

```sh
uv run --python 3.12 --with qiskit==2.6.3 python grove.py
uv run --python 3.12 --with qiskit==2.6.3 python -m unittest
uv run --python 3.12 --with qiskit==2.6.3 python grove.py copy.grove
```

ローカルの理想シミュレーションです。bell.groveでは000と101がほぼ半々になります。配線と初期配置を変えて、必要なCX命令数を比較できます。最後の例では自作言語の検査がcopyを拒否し、終了コード2で止まります。実機やクラウドの登録は不要です。

## 手元で試す

自由にダウンロードして実行してください。GitHub の Code → Download ZIP で展開するか、次のコマンドで取得し、このフォルダで上記の手順を実行します。

```sh
git clone https://github.com/KotaroMotoda/grove-quantum.git
cd grove-quantum
```

記載のシェルコマンドは macOS・Linux・Windows の WSL 用です。Python の実験では [uv](https://docs.astral.sh/uv/) を使うと依存パッケージを一時環境に用意できます。

## 量子ビットの配置を自動で選ぶ

[日本語版Colab](https://colab.research.google.com/github/KotaroMotoda/grove-quantum/blob/main/Quantum.ja.ipynb) をCPUで開き、準備を一度実行。実機契約やAPIキーは不要です。

1. **p49**　試行数を16から1,024に変更。途中で測定せずHを2回適用すると初期状態に戻ります。乱数種を固定しているので同じ条件では同じ集計を再現します。
2. **p50**　自動配置をオフにして三角形と直線を比較。直線のまま自動配置をオンにすると、左右が隣同士になりCXが4回から1回になります。左・中・右の割当先は (0,1,2) → (0,2,1)。直線の6配置のうち4配置が1回、2配置が4回です。
3. **p51**　測定前に両方へHを加えると、独立に準備した2ビットは確実に00になります。CXで結んだ2ビットは00と11が各50%です。末尾のcopyは意図したコンパイルエラーです。

[配置探索](layout_search.py) はCX数、回路の深さ、配置番号の順で選びます。初期状態から得る論理状態を各配置で照合。3ビットでの全探索であり、任意サイズでの最適化や実機時間の保証はありません。
