# AIに相談して画像データを使う

このページは、ChatGPTやCodexにプログラムの改造を依頼するときのガイドです。

## 使える関数

| 書き方 | できること |
| --- | --- |
| `datasets.list_available()` | 取得できるデータを一覧表示する |
| `datasets.list_tasks(audience="student")` | 生徒が選べる課題タイプとデータIDを表示する |
| `datasets.list_available(task="classification", audience="student")` | 課題タイプと対象者でデータを絞り込む |
| `datasets.list_preview()` | 権利確認中の教師向けプレビューを一覧表示する。正式提供ではない |
| `datasets.info("tomato_leaves")` | データの内容と出典を調べる。引数なしなら一覧を返す |
| `datasets.get("tomato_leaves")` | 固定Releaseを取得し、検証して展開する |
| `datasets.get("indoor_plant_varieties")` | CC BY 4.0の観葉植物7種類・1,162枚を取得する。出典・変更内容を表示する |
| `datasets.get("geoset_ennea")` | CC BY 4.0の製図用具画像と物体位置注釈を取得する |
| `datasets.get("fabricspotdefect")` | CC BY 4.0の布画像と汚れなどの位置注釈1,014枚を取得する |
| `datasets.get("trashnet")` | MITのTrashNet 2,527枚を使い、6素材クラスと生活空間写真の違いを比べる |
| `datasets.get("vifoodlabel")` | CC BY-NC 4.0の食品包装画像600枚から、9項目のOCR整理結果を評価する。非商用のみ |
| `datasets.get("energy_meter_digits")` | CC0の数字切り出し977枚で0〜9分類を試す。メーター全体の値は読まない |
| `datasets.get("トマトの葉")` | 登録済みの日本語名で取得する（曖昧検索はしない） |
| `datasets.cache_info()` | checkout外にあるデータキャッシュの容量を確認する |
| `datasets.clear_cache("tomato_leaves")` | 指定データのキャッシュを削除する。引数なしなら登録済みデータをまとめて削除 |
| `data.to_df()` | 画像パス・ラベル・分割をDataFrameにする |
| `data.to_torch_dataset(split="train", image_size=(64, 64))` | 遅延読み込みのPyTorch Datasetにする |
| `data.show_examples(9)` | 画像例を表示する |
| `data.masks_dir` | 領域分割のマスク保存先を参照する |
| `models.ResNetClassifier()` | ResNet18の特徴と学習する出力層で画像を分類する |
| `models.ResNetRegressor()` | ResNet18の特徴と学習する出力層で数値を予測する |
| `model.fit(X, y)`、`predict(X)`、`score(X, y)` | 分類・回帰の学習、予測、評価をscikit-learn風に行う |
| `classifier.predict_proba(X)` | 分類クラスごとの確率目安をNumPy配列で得る |
| `ocr.load()`、`reader.predict("image.jpg")` | 固定版PP-OCRv5で画像の文字・信頼度・位置を読む。GPU優先、なければ警告付きCPU |
| `vision.load_detector()`、`detector.predict("image.jpg")` | COCO 80カテゴリの位置とラベルを検出する。GPU優先、なければ警告付きCPU |
| `vision.load_segmenter()`、`segmenter.predict("image.jpg", box=(x1,y1,x2,y2))` | 指定した枠や点に沿ってマスクを作る。SAM自体は対象名を返さない |
| `generation.load()` | GPUではSDXL、CPUではTiny-SDで画像を生成する。モデルは呼び出し時に取得 |
| `datasets.get("festival_icons")` | LoRA用画像と説明文を取得する |

`list_available()`の`task`は`ocr`、`classification`、`detection`、`regression`、`segmentation`、`lora`のいずれかです。正式APIに表示されない候補は、台帳上の調査候補であり、取得可能・教材利用可能とは限りません。`include_preview=True`は教師が確認するときだけ指定します。OCRの合成レシート候補は準備中で、Release公開までは一覧にも取得例にも出ません。

検出と領域分割の基盤モデルは[使い方と限界](vision.md)を参照してください。COCO外の物体や意味領域分割を扱えるとは限りません。モデルの初回取得には数百MBの通信・保存容量が必要です。

RDD2020 Japanは`datasets.get("rdd2020_japan")`で取得できます。日本の道路画像7,900枚を使い、縦ひび・横ひび・亀甲ひび・ポットホールを囲みます。約642 MBのダウンロードが必要です。CC BY-NC 3.0に従って非商用の教育目的で使い、出典・変更内容を表示してください。2020年頃の画像なので、現在の道路状態・安全性・修繕順位の判断には使いません。

TrashNet（2,527枚、MIT）は`datasets.get("trashnet")`で取得できます。6種類は素材の見た目のラベルです。白背景で撮影されたデータなので、自宅で撮った画像を追加して撮影環境の差を調べてください。日本の自治体の分別ルールは自治体の公式情報で別に確認します。

ViFoodLabelは食品包装の文字をOCRで整理する課題候補です（600枚、CC BY-NC 4.0、非商用のみ）。`datasets.get("vifoodlabel")`で取得できます。JSONは9項目の構造化正解で、文字単位の全文正解ではありません。期限や注意書きはモデルだけで判断しません。

電力量計データは数字枠だけを切り出した分類データ（977枚、CC0）として整形済みです。Release公開後に取得APIへ追加します。最初に0〜9を分類する課題向けで、桁・小数点を含む検針値の読み取りには追加の設計と検証が必要です。

LeFood-Setは`datasets.get("lefood_set")`で食前・食後画像524組を取得できます。`to_df()`に実測重量、見た目評価、残量比とpair単位のsplitが含まれます。出典と変更を表示し、日本の給食や健康判断へ一般化しません。

FruitSeg30は領域分割向けの29クラスartifactを固定Releaseで公開済みです。公開版を`pip install cv-data-lesson`で導入すると`datasets.get("fruitseg30")`で取得できます。`data.to_df()`で画像とマスクの組を確認し、`data.to_torch_dataset()`から画像テンソルと濃淡マスクを読み込めます。マスクは元の0〜255階調を保ち、PyTorch変換時も閾値で二値化しません。

Road Traversing Knowledgeは多クラス領域分割です。`data.classes`の13クラス（背景を含む）に対応し、`to_torch_dataset()`はクラスIDを保った`torch.long`マスクを返します。各画素のIDをクラス番号として扱い、二値マスク用の損失関数へそのまま渡さないでください。クラス8は一覧にはありますが、元の全マスクで未出現です。データは公式train/validationのみで、test splitはありません。

観葉植物の画像1,162枚は`datasets.get("indoor_plant_varieties")`で取得できます。`data.to_df()`でクラスと分割を見たり、`data.show_examples(8)`で画像を確認したりできます。完全一致重複を10枚除き、長辺512px以下へ縮小し、GPS等のEXIFを取り除いています。植物名を調べる学習用であり、有毒性・食用・病気・育て方・安全性は判断しません。

GeoSetEnneaは`datasets.get("geoset_ennea")`で136枚の画像と9クラスの物体位置注釈を取得できます。撮影場所はバングラデシュで、日本の文具や教室を代表しません。文具の商品名・ロゴは付随的に写ります。

学習済みLoRAの一覧と条件は`from cvlesson import loras`の`loras.list_models()`、または[画像生成ガイド](image-generation.md)で確認できます。使うモデルを`generation.load(lora="pixel_art_sdxl", device="cuda")`のように指定し、生成ごとに`generate(..., lora_scale=0.6)`でLoRAの強さを0.0〜1.0に調整できます。重みは配布せず、固定版から初回利用時に取得します。`festival_icons`は別の学習素材で、権利確認中のため生徒向け取得対象ではありません。

日本語OCRは`from cvlesson import ocr`から使います。`ocr.load()`はGPUを優先し、GPUがなければ警告を表示してCPUを使い、初回にPP-OCRv5 mobileの固定モデルを取得します。GPUを必須にする場合は、PaddlePaddleのGPU環境を確認して`ocr.load(device="gpu:0")`と明示してください。`reader.predict()`の結果に含まれる信頼度は正解を保証しないので、元画像と照合してください。詳しくは[OCRの使い方](ocr.md)を参照してください。

`get()`は`DatasetBundle`を返します。`root`、`images_dir`、`labels_csv`、`metadata_jsonl`、`kind`、`task`、`manifest`、`version`、`classes`、`class_names_ja`、`splits`、`license_info`、`source_info`を参照できます。トマトの葉では`train_dir`と`test_dir`も使えます。監査状態とレポートは`datasets.info("tomato_leaves")`で確認します。

データは`get()`を呼んだときだけダウンロードし、既定ではリポジトリ外の`XDG_CACHE_HOME/cvlesson`（未設定なら`~/.cache/cvlesson`）に保存します。`cache_info()`は登録済みデータの保存量を返し、`clear_cache()`はそのキャッシュだけを削除します。学習や読み込みが終わってから削除してください。削除後は、再取得時にネットワーク接続が必要です。

## 最近追加したデータ

- `datasets.get("recyclable_waste")`：リサイクル素材の画像分類。ポルトガルで撮影され、現地の分別規則を示すものではありません。
- `datasets.get("bangladeshi_ewaste_image")`：12種類の廃棄物品の物体検出。緑色の布上で撮影され、polygon注釈の一部を外接矩形に変換しています。現実のごみ分別や医療廃棄物の処理には使いません。
- `datasets.get("orange_fruit")`：オレンジの画像を5つの元カテゴリに分類します。分類の試作、撮影条件の比較、画像整理などに応用できます。鮮度・食用可否・食品安全・病気の判定はできません。

いずれも初回取得時に固定版ZIPをダウンロードし、サイズとSHA-256を照合します。利用条件と変換内容は各データの説明を確認してください。

## AIに伝えること

目的、使うデータID、変えたい処理、実行環境、成功条件を伝えると、AIがコードを提案しやすくなります。

> Google Colabで、`cvlesson.datasets.get("tomato_leaves")`で取得した画像から5種類を分類するPythonコードを書いてください。`data.train_dir`と`data.test_dir`を使い、CPUでも動く小さな畳み込みニューラルネットワークを使ってください。データの読み込みから評価までをセルごとに分け、画像や正解ラベルは書き換えないでください。

> `cvlesson.datasets.get("festival_icons", allow_preview=True)`で教師向けプレビューとして取得した`labels.csv`の`image,caption`を読み、最初の5行を表にするコードを書いてください。権利確認中の素材なので、画像・説明文は変更・再配布しないでください。

**注意：** `models`が提供するのはResNet18の固定特徴抽出器と出力層を学習する分類・回帰です。OCRは学習済みモデルの推論、画像生成はGPU時のSDXLまたはCPU時のTiny-SDと登録LoRAの推論です。Tiny-SDはLoRAとimage-to-imageに対応しません。独自CNNの学習、OCR・検出・領域分割の追加学習、LoRA学習は提供していません。自動切替の実モデル確認状況は[インストールと検証状況](installation.md)を確認してください。

## AIにデータの検査結果を説明してもらう

開発者・教員は `python -m cvlesson.audit festival_icons --check-images --check-similar --report report.json` で検査できます。生成された `report.json` をAIに渡し、「検査に失敗した項目と、類似画像候補を説明して」と依頼できます。類似候補は目視確認用で、自動削除や重複確定は行いません。画像や配布元の変更、権利上の利用判断はこの操作に含まれません。

FabricSpotDefectは`datasets.get("fabricspotdefect")`で布の画像1,014枚とspot位置注釈を取得できます。画像中のspotの位置を検出し、柄や照明による結果の違いを比較できます。洗濯前の確認などは使用例です。衣類の清潔さ、着用可否、安全性や汚れ落ちを判定するものではありません。

Orange Fruitは`datasets.get("orange_fruit")`でオレンジの見た目5カテゴリを取得できます。分類の試作、画像の整理、背景・照明で結果がどう変わるかの比較などに応用できます。ラベルは元データの画像カテゴリであり、食べられるかや食品の安全を決めるものではありません。


## 新しく追加した課題データ

- `datasets.get("indoor_waste_image")`：屋内の紙・プラスチック・キャップ等を検出し、清掃箇所の確認を補助します。地域の分別ルールは別に確認します。
- `datasets.get("wastesegcluster")`：ダッカ周辺の水辺ごみを検出します。日本の水辺の状態や水質には一般化しません。
- `datasets.get("fire_recognition_image")`：火・煙の教材画像を分類します。元ラベルは実場面の安全を示さず、警報・避難判断には使いません。
- `datasets.get("agrifreshnet")`：青果の見た目を24カテゴリに分類します。元ラベルの日数は期限ではなく、可食性・食品安全を判断しません。
- `datasets.get("brazil_road_potholes")`：ブラジルの道路画像2,235枚と穴マスクを取得します。穴領域を画像上に示し、位置や面積、予測結果を比べられます。道路の記録などは使用例です。日本の通学路の安全性や修繕の必要性は判定しません。
- `datasets.get("click_trash")`：屋外のごみ画像1,126枚と位置を示すbboxを取得します。ごみの位置検出や画像上の記録、清掃活動の共有などに応用できます。画像はインドで撮影され、日本の街を代表しません。分別・危険性は判定しません。
- `datasets.get("obstacles_assistance")`：歩道画像1,250枚から段差・柵・穴・ポール候補のbboxを取得します。物体の位置記録や地図への表示などに応用できます。物体が通行を妨げるか、移動できるかはモデルだけで判断せず、地域の人・当事者が現地で確認してください。


## 新規2コマ演習：自分の画像がない場合

学校が許可した画像生成AI（例：Gemini）に、架空の試験用画像を依頼して保存し、Notebookにアップロードすることもできます。例：机の上にラベルのないボトル3本が並ぶ写真風画像、架空の文化祭案内、背景の異なる果物の画像。生成した画像の文字や個数は指示どおりとは限らないため、実画像を見て期待する結果を決めます。実在する人物、個人情報、機密資料は外部サービスへ送らないでください。生成画像だけで現実の性能を評価したことにはなりません。実用性は実写でも確認します。

開発候補ブランチでは`display.render/show/save(..., show_labels=False)`を復元し、枠などを残して文字ラベルを非表示にできます。公開版への反映は受け入れ完了後です。


### 新規2コマ演習の候補版API
`from cvlesson import lesson`から`lesson.profile(method)`で技術・extra・サンプルID、`lesson.prompt_context(method)`で実装と一致する関数シグネチャと制限を取得できます。methodはocr/detection/segmentation/generation/classification/regressionです。これらはモデルやデータをダウンロードしません。候補版は`lesson.verify_install(version=...,commit=...)`で固定コミットを確認します。OCR/検出/分割の位置はEXIF補正後画像が基準です。現時点は未公開の開発候補です。

## 2コマ演習の実装との同期

開発候補では `cvlesson.lesson.profile`、`install_packages`、`verify_install`、`prompt_context` を使い、登録済み機能・実際の関数シグネチャ・依存・版に基づく相談文を作ります。生成AIに架空のAPIを提案させず、既存の動くコードを出発点に変更します。画像生成でLoRAを使う場合は依存の事前検査が働きます。学校向けの標準演習は `lora=None` とし、Colabでの実推論確認を別途実施します。
