# CV_data 開発計画

更新日：2026-12-16

## 今回の作業単位：2コマ演習対応・既存教材互換性回復

対象仕様：5.1〜5.4、6、7。基準は開発ブランチ 0d92b68febc9ff2bce2c63dbb9d34a9934f5056b（0.1.6）。既存教材を変更せず、新規教材の技術体験、課題選択、相談・実装・評価・改善を支える。

順序：
1. 旧APIのshow_labelsを復元し、検出・OCR・合成表示の回帰テストを実施する。
2. EXIF補正を画像の共通入力処理に適用し、OCR・検出・領域分割・分類回帰・画像変換・表示の向きと座標をそろえる。パス/Pillow、補正済み入力、入力非破壊、推論-描画連携をネットワーク不要テストで検証する。新規演習の候補版と公開版の参照・依存関係を区別し、実機受け入れまで版の切替をしない。
3. PaddlePaddleのColab導入手順、LoRA/torchao/PEFT互換、CPU生成の実習設定を実機で確認する。
4. 新規2コマ教材の技術体験・画像アップロード・生成AIによる架空テスト画像の作成案内・版固定プロンプト・復旧手順を作り、CPU/T4で検証する。
5. 既存API・Notebookの回帰試験、時間測定、教員/初学者視点の監査後に版を切り替える。公開は別途承認後。

受け入れ条件：show_labels=Falseで枠等を保持しラベルを描画しないこと、既定表示および件数制限の互換性、新規教材は試験画像の入手に行き詰まらず、生成画像と実写の評価の区別を明示すること。実行していないColabやモデルを合格扱いしない。

進捗：show_labelsをrender/show/saveに復元。対象display.pyを抽出したローカル隔離テストで新規5件成功（既定、False、件数上限、show/save、誤った型）。全リポジトリテスト、CI、Colab実機は未確認。続いて画像入力のEXIF統一、LoRAのPEFT依存復元と旧torchao事前検出、lessonモジュール（技術別設定・API文・固定commitの検証）を実装。全155件のネットワーク不要テスト成功。Colab実機でのOCR/PaddlePaddle・LoRA互換性と授業時間の検証は継続。

## 今回の作業単位：初回公開フィードバックから0.1.6までの引き継ぎ文書

対象仕様：全体。公開版0.1.0の利用者指摘から0.1.6までの修正経緯、互換性判断、検証の根拠と未確認範囲を、プロジェクトに参加していない開発者が追える文書にまとめる。

順序：リリースタグ・修正コミット・仕様書・QC記録を照合し、利用者指摘への対応と後続監査で追加発見した問題を分けて記載する。確認できない実測や解決状況を推測で補わない。

受け入れ条件：初期指摘ごとに現状・修正・根拠を追跡できる。リリース履歴、現在のAPI運用、公開版に対する検証と未検証を示す。読み手が次の作業者と利用者へ正確に説明できる。

進捗：完了。[利用者フィードバック修正の申し送り](feedback-fix-handoff.md)に初期指摘と受け入れ後の追加修正を整理した。

## 今回の作業単位：cv-data-lesson 0.1.6の公開

対象仕様：5.1、5.3、6、7。監査済みコミット`afbecc718f0bcb511d1f68b55fb8ddb774b8757a`のbbox補正・OCR表示改善と、AUD-01を修正したNotebook参照を新しい安定版として配布する。利用者がバージョンを指定せず`pip install cv-data-lesson`を実行したとき、この版を取得できるようPyPIへ公開する。

順序：
1. 仕様へ、表示時の任意件数制限と従来呼び出しの互換条件を記録する。
2. パッケージ版と公開受け入れNotebookを0.1.6へ合わせ、QC記録を公開前状態に更新する。
3. ネットワーク不要テスト、Notebook静的検査、wheel/sdist build・metadata・禁止バイナリ検査を実行する。
4. 変更を作業ブランチへコミット・pushし、Python 3.11〜3.13のCI成功を確認する。
5. `v0.1.6` GitHub Releaseを公開し、Trusted Publishing workflowでPyPIへ配布する。
6. PyPIの0.1.6と通常のバージョン指定なしインストールを確認し、公開QC記録を更新する。

受け入れ条件：PyPIとGitHub Releaseが0.1.6を指し、公開workflowのbuild・publishが成功する。PyPIメタデータにwheelとsdistが存在し、`pip install cv-data-lesson`の解決版が0.1.6になる。公開後の確認結果を、Colabで未実施のCPU/T4/OCRモデル実測と混同しない。

進捗：完了。`daa77d73e1a72b201595471a1d9b03be784c03e0`で版更新し、CI run [#45290458222](https://github.com/708san/CV_data/actions/runs/45290458222)が成功。GitHub Release [v0.1.6](https://github.com/708san/CV_data/releases/tag/v0.1.6)とPyPI Trusted Publishing run [#45290816291](https://github.com/708san/CV_data/actions/runs/45290816291)が成功し、wheel/sdistを公開。PyPI 0.1.6 JSONで最新版と両配布物を確認。Colabでの新規`pip install`実測は未実施。

## 今回の作業単位：公開受け入れで発見した検出枠・OCR表示・OCR導入不整合の修正

対象仕様：4.2、4.3、5.3、5.4、6、7。公開0.1.5の実行結果で、DETRの極小範囲外bboxが共通表示APIを停止させる問題、OCRの文字ラベルが実画像上の文字や他のラベルと重なって読みにくくなる問題、Colabの既存依存とOCR extraの衝突を確認した。公開0.1.5は変更せず、修正版候補と受け入れNotebookを整合させる。

順序：
1. DETRのbbox補正を公開結果の契約として回帰テストで固定し、表示・保存へ直接渡せることを確認する。
2. 共通表示APIのラベル配置を、対象polygon・他の注釈・既存ラベルを避け、画像内に収める処理へ修正する。OCR実画像の表示・保存をNotebookで目視確認できるようにする。
3. OCR extraのColab導入で、PaddleOCR/PaddleX互換に必要な依存とColab標準の無関係な`langgraph`依存を混同しないよう、導入手順を専用環境前提として明示する。Colabのrequests固定値は公式ランタイムと一致させる。
4. 添付された公開受け入れNotebookの実行結果を再現する回帰セルを追加し、DETR/SAM、画像生成、OCR、共通表示を途中停止せず確認できるようにする。
5. ネットワーク不要テスト、Notebook静的検査、差分検査を実行する。公開版の問題と修正版候補の検証結果を混同しない。

受け入れ条件：DETRの公開`Detection.box`は有限で画像範囲内にあり、`display.render/show/save`へ直接渡せる。OCRの文字ラベルは対象polygonを覆わず、可能な範囲で他のOCR polygon・既存ラベルと重ならず、画像外へ出ない。OCR導入手順はPaddlePaddleを別途導入する理由と、Colab既存依存との非互換を明示する。受け入れNotebookは実画像のOCR・DETR・SAM表示と保存を実行し、処理成功だけを可視化成功と扱わない。

進捗：実装中。公開0.1.5での実測結果は、DETR表示失敗、OCR実レシートのラベル過密、OCR導入時の依存衝突として記録した。

## 今回の作業単位：受け入れNotebookの実装参照を監査対象へ一致させる

対象仕様：5.1、7。監査報告AUD-01で、8件のColab Notebookが表示API更新前の固定コミットを導入しながら、新しい`max_detections`・`max_ocr_lines`引数を使っていることを確認した。Notebookが検証する実装とセル内API呼び出しを一致させる。

順序：
1. `afbecc718f0bcb511d1f68b55fb8ddb774b8757a`に新表示APIが含まれていることを確認し、対象Colab Notebookの固定参照をこのコミットへ統一する。
2. Notebook参照の回帰テストを更新し、表示APIの`render`・`show`・`save`がNotebookで使う任意キーワード引数を受け付けることも検査する。
3. Notebook JSON・セル構文・参照SHA・ネットワーク不要テストを実行し、結果を記録する。

受け入れ条件：8件すべての固定参照が表示API更新を含む同一コミットを指し、テストが参照値とAPI引数の対応を検査する。授業Notebookの通常pip導入と公開版受け入れNotebookの目的は変更しない。

進捗：監査報告AUD-01を受け、8件のColab固定参照とNotebook整合性テストを`afbecc718f0bcb511d1f68b55fb8ddb774b8757a`へ統一した。`render`・`show`・`save`の3 APIがNotebookで使う`max_detections`・`max_ocr_lines`をキーワード専用引数として受け付ける検査を追加。Python 3.13で全138テスト成功（任意依存不足による35件skip）、Notebook JSON・コードセル・固定参照検査成功。Colab全セルの実行は未確認。

## 今回の作業単位：0.1.5公開版の検出結果境界修正と本格受け入れ（第6再監査）

対象仕様：3.3、4.2、4.4、4.5、5.1、5.2、5.3、6、7。公開版Colabで確認された、DETRの推論枠の極小範囲外値による表示失敗を修正し、実画像の表示・保存まで通る本格受け入れを整備する。授業Notebookは通常の`pip install cv-data-lesson`を維持し、固定参照は受け入れNotebookに限定する。

順序：
1. DETRの推論枠を画像範囲内へ補正し、完全に画像外またはゼロ面積の枠を除外する回帰テストを追加する。
2. CPU・T4・OCR専用ランタイムを分け、データ・bbox・split・表示・ResNet・DETR・SAM・Tiny-SD・SDXL・OCRを実測できる本格受け入れNotebookを整備する。
3. 回帰テスト、配布物検査、Notebook静的検査、CIを実施し、公開版の修正版を新規Colabで再確認する。

受け入れ条件：DETRの公開`Detection.box`が画像範囲内で、表示・保存APIへ直接渡せる。完全に画像外またはゼロ面積のモデル枠は公開結果へ残らない。本格受け入れNotebookが実データのDETR/SAM表示・保存まで確認し、前回のbbox・split・配布物条件を維持する。修正版のwheel・sdist・PyPI・GitHub Releaseの版が公開後に一致する。

進捗：前回までにbbox、split、非有限OCR値、表示保存失敗、PyTorch Datasetの`valid`、Pillow日本語フォント探索、受け入れNotebookの独立importを修正した。第5再監査でOCR信頼度の欠損・範囲外値を拒否する実装と回帰テスト、本格受け入れNotebookを追加し、`v0.1.5`をGitHub ReleaseとPyPIへ公開した。本格受け入れNotebookでは実データ表示、実bbox重ね合わせ・保存、分類用実データのResNet入力、実画像のDETR/SAM入力、単独・合成可視化、実レシートのOCR表示・保存を追加した。GeoSetEnnea（検出用）を分類用として参照していたNotebook不具合を`fresh_rotten_fruits`へ修正し、CI run `45268288516`で成功した。第6再監査でDETRの極小範囲外枠を表示前に補正する。Colab実測は継続中。

## 今回の作業単位：公開監査記録の安定化と0.1.4公開

対象仕様：6、7。0.1.3公開版監査で確認された、公開タグ内のQC表・PyPI公開手順に残る「公開待ち」「候補」などの状態依存記述を整理する。実測していない重いモデルやColab環境は未検証として明記し、Release公開後も文書が事実と矛盾しない形式へ変更する。ライブラリ本体の挙動は変更せず、文書・版更新を0.1.4として公開する。

順序：
1. `final-qc-checklist.md`を、公開後も古くならない「実装確認」「CI/配布物検査」「公開版実行確認」「未検証」の区分へ整理する。
2. `pypi-release.md`を特定旧版の公開状態に依存しない公開手順へ整理し、現行版の確認先をPyPI/GitHub Releaseへ統一する。
3. README、インストール案内、クイックスタート、公開受け入れNotebookを0.1.4へ更新する。授業Notebookは通常の`pip install cv-data-lesson`を維持する。
4. 0.1.4のCI、配布物検査、Notebook静的検査を実施し、GitHub ReleaseとPyPI公開後に公開版の基本APIを隔離環境で確認する。

受け入れ条件：0.1.4の公開タグに、0.1.2/0.1.3を現行公開候補として示す記述や、公開済みなのに「公開待ち」とする記述がない。未実測のCPU/T4/OCR/全量データ検証は未検証と明記される。PyPI・GitHub Release・配布版の版表示が一致する。

進捗：監査報告を確認し、文書の状態依存記述を整理した。コード変更は行わず、0.1.4候補の版・README・公開手順・QC表・受け入れNotebookを更新した。CIと配布物検査、Release/PyPI公開後の基本API確認を行う。

## 今回の作業単位：公式validation分割の保持と0.1.3再監査

対象仕様：3.3、5.1、6、7。0.1.2公開版監査で確認された、公式`val`を持つ分類データへtrainの一部を追加して`val`へ移す仕様不一致と、公開タグに古いQC表が残る問題を修正する。0.1.2のタグ・Releaseは変更せず、修正後を0.1.3として公開し、PyPI公開版から再監査する。

順序：
1. 仕様書へ、公式`val`/`valid`がある分類データは公式splitを保持し、validationがない場合だけtrainから作る要件を記録する。
2. `_effective_splits()`を修正し、公式validationの有無によって再分割の有無を決める。分類artifactの`valid`も必要な範囲で`val`へ正規化し、元表記を保持する。
3. 公式validationあり・なし、`val`・`valid`、`val_fraction`・`seed`の単体テストを追加する。
4. README、データ形式説明、QC表、PyPI公開手順、受け入れNotebookの版を0.1.3へ更新する。授業Notebookの通常`pip install cv-data-lesson`は固定しない。
5. ネットワーク不要テストと配布物検査を実施し、GitHub Release `v0.1.3`とPyPI公開後に公開版を隔離環境・Colabで再検証する。

受け入れ条件：公式`val`または`valid`を持つ分類データの件数が変わらず、`source_split`に元表記が残る。validationがない分類データでは従来どおり決定的なtrain/val分割が行われる。0.1.3の公開wheel・sdist、通常pip導入、QC記録、公開受け入れNotebookが同じ版を指す。

進捗：仕様変更を先に記録し、公式validation保持の実装・回帰テスト・CI・v0.1.3 Release/PyPI公開を完了。公開PyPIから0.1.3を隔離導入し、版・import元・カタログ・分類split回帰ロジックを確認した。重いモデルの公開版実測は未検証として残す。

## 今回の作業単位：監査指摘の修正と公開版での再検証

対象仕様：3.3、4.3、4.4、4.5、5.1、5.2、6、7。前回監査で確認したSAMのprompt形状、画像生成のモデル・LoRA・task互換性、PyTorch deviceの意味保持、分類split集計、Notebook・QC記録の不整合を修正し、次版を公開した後にPyPIから導入した公開版で検証する。授業Notebookの通常導入`pip install cv-data-lesson`は固定しない。公開版受け入れNotebookだけを対象バージョンへ固定し、開発版の実装テストと公開版の実運用テストを分ける。

順序：
1. 監査指摘を確定し、仕様書へdevice・モデル互換性・SAM入力形状・Notebook運用を記録する。
2. `cuda`と`cuda:0`を別GPU指定として保持し、`auto`の解決先と利用可能性判定を共通化する。表示上の同一GPU重複は避ける。
3. SAMの点・矩形入力をTransformersの契約へ合わせ、実プロセッサ契約を検査するテストを追加する。
4. generationの最終モデル・device・LoRA・taskを確定後、モデル取得前に互換性検証する。CPUのauto選択、明示SDXL、LoRA、image-to-imageをテストする。
5. 分類の`to_df(val_fraction=..., seed=...)`と集計結果の関係を明確にし、同じ条件で確認できるAPIとテストを追加する。
6. Notebookの開発版参照を最新40桁SHAへ統一し、授業Notebookの通常pip導入は維持する。QC表・公開物ハッシュ・テスト件数を更新する。
7. ネットワーク不要テスト、wheel/sdist検査、隔離wheel検査を通した後、版を更新してGitHub Release・PyPIへ公開する。公開後の新規環境で、データ・CPU/T4/OCR受け入れNotebookを実行し、公開版の検証結果として記録する。

受け入れ条件：非対応のモデル組合せがモデル取得前に明確なエラーになる。SAMの点・矩形promptが固定Transformers版のprocessorで受理される。`cuda`、`cuda:0`、`cuda:1`の指定が利用者の意図どおりに保持され、`auto`は利用可能なGPUを優先する。分類の分割件数表示がDataFrameの指定条件と矛盾しない。授業Notebookは通常pip、公開受け入れNotebookは公開版固定となる。公開後、PyPIから取得した新バージョンでネットワーク不要テスト相当の基本API、データ検証、CPU/T4/OCR実測を行い、開発版のテスト結果と混同しない。

進捗：仕様・計画を更新し、実装とネットワーク不要テストを完了（101件成功、任意依存不足による21件skip）。授業Notebookは通常pipへ戻し、公開受け入れNotebookは0.1.2固定へ更新した。GitHub CIのPython 3.11〜3.13テストと配布物検査に成功し、`v0.1.2`をGitHub Releaseへ公開、Trusted PublishingでPyPIへ配布した。公開PyPIから0.1.2を一時環境へ導入し、import・版・カタログ・主要データセット情報を確認済み。CPU/T4の重い実モデル再検証は公開版Colabで別途実行する。

## 今回の作業単位：PyPI 0.1.1公開候補と通常pip導入の確認

対象仕様：5.1、7。既存PyPI `0.1.0`が自動GPU優先・CPUフォールバック修正前だったため、公開版を`0.1.1`へ更新し、通常の`pip install cv-data-lesson`で新しいAPIを取得できる状態にする。

受け入れ条件：`pyproject.toml`の版が`0.1.1`、Python 3.13でwheel/sdist・twine・バイナリ混入検査が成功、隔離環境のwheelで`device="auto"`シグネチャを確認する。GitHub ReleaseとPyPI公開後に、外部の新規環境で通常pip導入とCPU/T4実モデルNotebookを実行する。PyPI公開までは`0.1.0`との差を明記し、公開済みとは扱わない。

進捗：`0.1.1`へ版を更新。ローカル配布物検査とwheel隔離インストールは完了。GitHubブランチはpush済み。GitHub CLIの認証が無効なため、Release作成とPyPI Trusted Publishingは未実行。

## 今回の作業単位：PyPI 0.1.1総合受け入れNotebook

対象仕様：3.2、3.3、4.1〜4.5、5.1、7。授業Notebookとは分離し、PyPIから`cv-data-lesson==0.1.1`を導入した新規Colabランタイムで、データ・モデル・入力検証・CPU/GPU切替をまとめて実測できるNotebookを作成する。OCRはPaddlePaddleとの依存関係を分けるため、同NotebookのOCRセルを専用ランタイムで実行できる構成にする。

受け入れ条件：CPU/T4の実行環境を判定し、公開版のバージョン、カタログ、GeoSetEnnea/RDD2020の元split・日本語ラベル・全bbox、ResNet、DETR、SAM、画像生成の自動切替、Tiny-SDの非対応引数、明示GPUの利用不可エラー、OCRの画像入力と壊れた画像エラーを判定する。モデル重みはNotebook実行時だけ取得し、リポジトリへ保存しない。

進捗：PyPI `0.1.1`を直接導入する総合Notebookを追加し、JSON・コードセル・インストールセルの静的検査を完了。CPU/T4の実モデル実行と、OCR専用ランタイムでの本番版実行はColabで確認する。

## 今回の作業単位：授業用の通常pip導入・指摘事項確認Notebook

対象仕様：3.2、3.3、4.1〜4.5、5.1、5.2、7。授業で実際に使う`pip install cv-data-lesson`を最初の導入手順にし、インストールされた版を表示したうえで、これまでの指摘事項をCPU/T4のColabランタイムで確認できるNotebookを追加する。固定版の再現試験は前項のPyPI総合受け入れNotebookに残す。

受け入れ条件：通常pip導入後に、カタログ・日本語ラベル・固定Releaseのデータ取得、`val`/`valid`の集計と元表記保持、RDD2020全bboxの範囲・有限値・件数、データ不整合の検出、ResNet/DETR/SAM/画像生成の`auto`切替と明示GPU境界を一括確認できる。Notebook内にCPUランタイムとT4ランタイムの実行順、切替方法、OCR専用ランタイムの分離を明記する。モデル重み・データは実行時のColabキャッシュにだけ保存する。

進捗：通常の`pip install cv-data-lesson`から始める授業用Notebookを追加。カタログ・全公開クラスの日本語ラベル・GeoSetEnnea/RDD2020のファイル整合性・全bbox・`val`/`valid`・モデルのCPU/T4自動切替・OCR分離を確認するセルを作成し、Notebook静的検査を完了。CPU/T4とOCRの実モデル実行はColabで確認する。

## 今回の作業単位：split・device表示・bbox検証の仕様整理と実装修理

対象仕様：3.3、4.3、4.5、5.1、5.2、7。現在の互換対応は検出`split`の集計を`valid`にし、DataFrameには配布元表記をそのまま返していたため、授業側で正規名が揃わず、`available_devices()`も`cuda`と`cuda:0`を同じGPUとして重複表示していた。ライブラリ出力の正規splitを`val`へ統一し、配布元表記は`source_split`へ分離する。PyTorchの標準表記に合わせ、`cuda`を第1GPUの公開正規名とし、`cuda:0`は入力時だけ受け付ける別名にする。bboxは実データと異常artifactの双方で境界検証を行う。

受け入れ条件：旧`val`/`valid` artifactを取得でき、検出DataFrameと`DatasetBundle.splits`の正規splitが常に`train`/`val`/`test`になり、元表記が`source_split`に残る。`available_devices()`に同一GPUの別名を重複表示しない。NaN、無限大、ゼロ幅、高い範囲外、annotation/YOLO不一致、画像・ラベル集合不一致を受け付けず、実RDD2020全bboxは通過する。関連仕様・Notebook・テストを更新する。

進捗：検出artifactは`val`/`valid`を受け入れ、ライブラリの`split`と集計を`val`へ正規化し、配布元表記を`source_split`へ分離した。PyTorch系の公開device名は`cuda`へ統一し、`cuda:0`は入力別名として受け付ける。bboxは小さなシリアライズ誤差だけを許容し、非有限値・ゼロ幅・意味のある範囲外・annotation/YOLO不一致を拒否する異常artifactテストを追加した。Python 3.11のネットワーク不要テスト96件は成功（任意依存不足によるskip 20件）。RDD2020全量と各モデルの新API実測はColabで再確認するまで未完了とする。

## 今回の作業単位：データ互換性・日本語ラベル・モデル実行環境の修理

対象仕様：3.3、4.1、4.2、4.3、4.4、5.1、5.2、7。固定Releaseを変更せず、`val`/`valid` splitの受け入れ、RDD2020の浮動小数点丸め誤差、全データの日本語ラベルと元ラベルの併記、機能別依存・device表記・学習速度・OCR入力検証・CPU/GPU境界を修理する。

順序：
1. 仕様0.16へ、元ラベルと日本語ラベルの両立、split互換、bbox許容誤差、進捗表示と特徴再利用、OCRデコード検証、`timm`、device別名、自動GPU優先・CPUフォールバック、Tiny-SDのLoRA拒否条件を記録する。
2. `datasets`の検出artifact validatorを`val`と`valid`の両方へ対応させ、元splitを保持する。bboxは実測した丸め誤差だけを許容し、無制限な範囲外値は拒否する。固定Releaseの再公開・再生成は行わない。
3. 全公開データの`class_names_ja`を点検し、Road Traversingの日本語名欠落、Orange、Fire、FruitSeg30、Indoor Waste、Fresh/Rotten Fruits、AgriFreshNETを修正する。`classes`・DataFrameの元ラベルは保持し、日本語列・表示を併記する。
4. `vision` extraへ`timm`を追加し、models・vision・generationのTorch系device表記を共通化する。既定はGPU優先の`auto`とし、GPUがなければ確認済みCPU経路へ切り替える。画像生成はTiny-SDをCPU用モデルとして実測し、LoRAを拒否する。
5. ResNetの凍結特徴を一度だけ計算して再利用し、epoch進捗と損失を表示する。OCRは画像をデコード検証し、WebP等を一時PNGへ変換するか、明確なエラーにする。
6. ネットワーク不要テストを追加し、Python 3.11〜3.13、Notebook、wheel、`git diff --check`を確認する。RDD2020全量取得とDETR/SAM・画像生成のCPU実測はColabまたは別計算機に分離する。
7. 授業Notebookと分離した`library_acceptance_test.ipynb`を作成し、固定commitからのインストール、軽量API、GeoSetEnnea/RDD2020の検証、ラベル・split・bbox、CPU/GPU境界を一括確認する。重いモデル推論は同Notebookの明示セルまたは別環境で実行し、授業の見出し・順序・記入欄には触れない。

受け入れ条件：GeoSetEnneaとRDD2020の固定artifactを、元splitを保持したまま取得・検証できる。bboxは実測した極小の丸め誤差だけを許容する。全公開クラスに日本語名があり、元ラベルと併記できる。`timm`が`vision` extraから導入され、Torch系で`cuda`/`cuda:0`等を一貫して扱える。ResNetは凍結特徴をepochごとに再計算せず進捗を表示する。OCRは壊れた・未対応画像を空結果として返さない。既定`auto`のGPU優先・CPUフォールバックと、明示GPU指定の厳格なエラーを各機能で確認する。Tiny-SDのCPU実モデル、DETR/SAMのCPU実モデル、GPU実モデルの実測範囲をColabで記録する。

進捗：仕様・計画を更新し、ResNet、OCR、DETR/SAM、画像生成の既定を`auto`へ揃えた。GPUがなければ警告を出してCPUへ切り替え、画像生成だけはTiny-SDへ切り替える。SDXLのCPU実行、Tiny-SDのLoRA、Tiny-SDのimage-to-imageは明示的に拒否する。固定SHA-256のデータ全量検証、既存のCPU/T4/OCR実モデル確認は完了済みだが、今回の`auto`経路とTiny-SD CPU、DETR/SAM CPUの実モデル確認は未実施。次に専用Colab受け入れNotebookを追加し、CPUとT4で各機能を実測してから検証済み範囲を更新する。

## 今回の作業単位：画像生成時のLoRA適用強度を指定可能にする

対象仕様：4.4、5.1、6、7。現状はLoRAを固定強度で読み込み、`generate()`から適用強度を変更できない。Diffusersの推論時scale指定を利用し、初心者が生成ごとにLoRAの影響を調節できるようにする。

順序：
1. 仕様0.14へ、`lora_scale`の既定値・範囲・LoRA未使用時の挙動を記録する。
2. この計画に、実装箇所・ドキュメント・Notebook更新・受け入れ条件を記録する。
3. `ImageGenerator.generate()`に`lora_scale=1.0`を追加し、値を0.0〜1.0に検証する。LoRAが読み込まれている場合だけDiffusersの推論呼び出しへscaleを渡す。LoRAなしでは通常生成を維持する。
4. 画像生成ガイドとColab Notebookへ強度変更の短い例と、値の意味を追加する。
5. 外部モデル取得なしでscaleの引き渡しと範囲検証を確認し、実環境未確認ならその旨を記録する。

受け入れ条件：既定値1.0の既存呼び出しを保ちつつ、利用者が`generate(..., lora_scale=0.5)`のように生成ごとに強度を指定できる。0.0〜1.0以外は明確なエラーになり、LoRAなしの生成挙動を変えない。コード・文書・Notebookの例が一致する。

進捗：仕様0.14、`ImageGenerator.generate()`、画像生成ガイド、README、AI改造ガイド、Colab生成Notebookを更新。`lora_scale`を0.0〜1.0、既定1.0とし、LoRA使用時だけDiffusersへ渡す。LoRAなしで既定値以外を指定した場合はエラーにする。PythonソースとNotebookコードセルの構文、`git diff --check`は成功。ユニットテストは未実行。Colabでの生成確認は未実施。

## 今回の作業単位：PyPI初回alpha公開候補の準備（公開・アップロードは保留）

対象仕様：5.1、6、7。基本依存を軽量に保ち、機能別extraとデータ・モデル本体の分離を維持したまま、初回PyPI配布候補を整える。PyPIへのアップロード、GitHub Release/tag作成はこの作業に含めない。

順序：
1. 現行メタデータとCIを確認し、候補名・alpha版番号・対応Python・MITコードライセンスを決める。データ・モデルの利用条件はパッケージコードのライセンスと混同しない。
2. README、インストール案内、クイックスタートをPyPI alphaの利用者向けに整え、PyPI未公開の時点でインストール可能と誤認させない。GitHub branch固定リンクは既定ブランチへ直す。
3. GitHub Release公開時だけ動くPyPI Trusted Publishing workflowを用意する。タグと`pyproject.toml`の版一致、wheel/sdist検査、画像・重み等のバイナリ非同梱を確認し、API tokenを保存しない。
4. PyPI側で必要なTrusted Publisher設定値・初回登録の注意を文書化する。公開名の確認結果は確認時点の観測として記録し、予約済みとは扱わない。
5. wheel/sdist構築、Twine metadata検査、既存のネットワーク不要テストと差分検査を実施し、PRでレビュー可能にする。

受け入れ条件：利用者がalphaの導入と機能別extraを区別できる。公開workflowはGitHub Releaseの`published`イベントのみで動き、手動実行やtag pushからPyPIへ送らない。公開前にversion一致・metadata・禁止バイナリ検査を通し、Trusted Publishing以外の秘密tokenを要求しない。実際のPyPIアップロード、GitHub Release/tag作成、mainへのマージは明示的な最終許可まで行わない。

進捗：メタデータを`0.1.0a1`へ更新し、PyPI公開前後の導入案内、Trusted Publisher設定表、Release限定workflow、CIのwheel/sdist build・Twine・バイナリ・wheel import smokeを追加。Python 3.11/3.13で85テスト成功（各16件skip）、workflow YAMLと`git diff --check`成功。ローカルのbuild/Twineは未導入で、PyPIへのDNS接続もできず隔離導入できなかったため、実配布物のbuild検査はGitHub CIで確認する。PyPI JSON APIは2026-11-13時点でHTTP 404。公開・Release作成は未実施。


## 今回の作業単位：分類Notebookの`predict_proba()`型不一致を修正

対象仕様：4.1、7。`_predict_values()`はNumPy配列を返す一方、`predict_proba()`がTensorを想定する`torch.softmax()`へそのまま渡し、ColabでTypeErrorになった。既存のscikit-learn風Estimator APIの不具合として修正する。

順序：
1. 仕様4.1の出力層学習と`fit/predict/score`中心の呼び出し方を確認する。仕様変更は不要な不具合修正とする。
2. `predict_proba()`へ渡す前にNumPy logitsをTorch Tensorへ変換し、返り値を既存の確率目安のNumPy配列形式で保つ。
3. ネットワーク・モデル重みを使わず、NumPy形式のlogitsがsoftmaxに渡り、各行が正規化されるテストを追加する。
4. 分類・回帰Estimatorと基盤モデルAPIの呼び方を、実装と説明文書から短い対比で提示する。
5. 全ユニットテスト、Notebook検査、差分を確認する。Colab実画像で再実行していない部分は未確認と記録する。

受け入れ条件：Colabログの`softmax input must be Tensor, not numpy.ndarray`を修正し、`predict_proba()`が形状`(サンプル数, クラス数)`の行ごとに正規化された確率目安を返す。既存の分類・回帰のscikit-learn風Estimator APIとOCR/vision/generationの用途別APIを混同させない。

進捗：`predict_proba()`でNumPy logitsを`torch.as_tensor()`に変換してからsoftmaxへ渡す修正を実装。外部モデルを使わない型変換・確率行和のテストを追加。分類・回帰EstimatorとOCR/DETR/SAM/SDXLの呼び出し方をクイックスタートへ追記し、確率配列の形状と意味を文書化。Python 3.13で全85テスト成功（16件skip）、`git diff --check`成功。ユーザーがColab分類Notebookの実行を確認済み。回帰Notebookと他機能の再確認は未実施。

## 今回の作業単位：Notebookのケアレスミス検査とMatplotlib日本語表示

対象仕様：5.1、6、7。分類Notebookのインストール行で閉じ引用符が欠けた不具合をきっかけに、全Notebookの変数・実行順・構文・インストール指定を再点検し、ライブラリ自身が作るMatplotlib図を日本語表示できるようにする。

順序：
1. 仕様0.13に、Matplotlibの日本語フォント自動設定、機能別依存、Notebook公開前の静的検査要件を記録する。
2. この計画へ、全Notebook監査、再発防止の自動検査、`display` extraへの`japanize-matplotlib`追加を記録する。
3. すべての配布Notebookを解析し、JSON/Python構文、未定義名、セル実行順、`%pip install`の引用符と固定参照を確認する。誤りは最小限に修正し、既存Notebookの見出し・記入欄・授業順を保つ。
4. `DatasetBundle.show_examples()`で日本語設定を遅延適用する。フォント名のrcParams設定だけに依存せず、IPAexGothicの実ファイルを`FontProperties`でタイトル・注釈へ明示し、依存案内とテストをそろえる。
5. ネットワーク不要テスト、Notebook全件検査、パッケージメタデータ、差分を確認する。

受け入れ条件：全Notebookのセル構文と静的変数検査が通り、導入セルからimportまでの順序が正しく、pip行の引用符・固定参照に誤りがない。ライブラリのMatplotlib出力は`display` extra導入時に日本語フォントを自動設定し、コアimportやMatplotlibを使わない機能では日本語化依存を読み込まない。Colab実行をしていないものは未検証と記録する。

進捗：全配布Notebookを調べ、分類Notebookの未定義`df`を`frame`へ修正。標準ライブラリだけでNotebook JSON・セル構文・セル間グローバル名・pip引用符・CV_data Git URLの40桁固定参照・install前のimportを確認するテストを追加。`display` extraに`japanize-matplotlib`を追加し、`show_examples()`内で描画時だけ日本語フォント設定を適用。`display`にDataFrame依存も含め、表示導線の追加指定を減らした。Python 3.13で全84テスト成功（16件skip）、Notebook検査3項目成功、`git diff --check`成功。Colab画面でGlyph警告と日本語の豆腐表示を確認。IPAexGothicフォントファイルをタイトル・注釈へ明示する実装とmock testを追加し、関連10テスト成功。完全な描画依存がこの環境になく、実字形のレンダリングと修正版のColab再実行は未確認。ruff/pyflakesの一時導入はネットワークDNS制限でできなかったため、標準ライブラリ検査で確認。

## 今回の作業単位：初心者向けの導入・データ・推論体験を改善

対象仕様：1、3、4、5、6、7。ColabでOCR CPUとDETR/SAM T4の実モデル推論を確認済み。初回インストールから入力・結果確認・データ利用までの使いやすさを改善する。

改善計画：[利用しやすさ改善計画](usability-plan.md)。対象は導入方法、課題からのデータ選択、データ形式とモデル入力の接続、各モデルの出力表示、課題解決例、実環境での再現確認。

順序：
1. 実測済み環境・API・データ形式をコードと文書から棚卸しし、現状説明の食い違いを直す。まず`docs/installation.md`と`docs/vision.md`のDETR/SAM確認状況を更新する。
2. 初心者の利用導線を、CPUローカル・Colab CPU・Colab T4と機能別extraごとに整理する。PyPI公開前後のインストールコマンドを区別する。
3. `DatasetBundle`の各task形式とモデルAPIを対応表にし、取得後のサンプル表示、画像・ラベル・注釈へのアクセス、モデル入力までの変換手順を確認する。
4. APIの入力型と戻り値を機能横断で比較し、パス変換・結果の可視化・保存に必要な最小の共通体験を設計する。新APIが仕様にない場合は仕様書を先に更新する。
5. 課題選択から実行・結果確認までを通す短い例と、各taskの1機能Notebookを用意する。
6. 既存の単体テストに加え、新規環境・Colabでの主要フローを確認し、対応環境と限界を記録する。

受け入れ条件：機能ごとの導入選択が明確で、掲載データの取得から内容確認・タスク形式へのアクセス方法が分かり、画像入力からモデル結果の確認までのコードが簡潔で一貫する。ライセンス・データ形式・モデル出力の意味・GPU明示選択・遅延取得を維持する。実測していない動作は確認済みと書かない。

進捗：仕様0.12へ利用者自身の画像を使う要件を追加。クイックスタートにローカルパス/Colabアップロードを追記し、DETR/SAM Notebookはアップロードまたは合成画像を選べる形に更新。SAMの矩形入力を画像サイズに合わせた。今回、分類Notebookを独自CNNから`ResNetClassifier`へ変更し、登録済みトマト画像でtrain/validation/test・推論を確認可能にした。LeFood-Set用`ResNetRegressor` Notebookを追加。OCR Notebookに非商用条件を明記した公開実レシート推論、DETR/SAM NotebookにFruitSeg30 test画像と正解マスク比較を追加。SDXL/LoRA Notebookに任意の利用者画像を使う選択を加えた。全NotebookのJSON・コード構文、`git diff --check`、Python 3.13テスト79件成功（16件は任意依存不足でskip）を確認。Colab上での新しいデータ取得・学習・推論・実画像表示は未確認。

### 今回の作業単位：分類・回帰・推論APIを実データで確認するNotebook

対象仕様：3.2、4.1〜4.3、5.4、6、7。既存の分類Notebookは独自CNNを学習しており、提供APIのResNet分類Estimatorを検証していない。実データを使う分類・回帰の学習/分離評価と、OCR/SAM基盤モデルの実画像推論を確認するColab手順を整える。

順序：
1. 仕様・データ説明・コードから分類用`tomato_leaves`と回帰用`lefood_set`の固定版、権利表示、列名、split、ターゲット単位を確認する。データartifactは既存の固定取得APIを使い、Notebookへ複製しない。
2. `notebooks/cv/classification_v1.ipynb`の見出し・授業順・記入欄を保ち、独自CNN部分をResNetClassifierの`fit/predict/predict_proba/score`を使う実データ例へ更新する。
3. Colab用にLeFood-SetのResNetRegressor Notebookを追加し、画像ペアでの学習、validation/testのR²、実測値と予測値の比較を含める。
4. OCR NotebookではCC BY-NC 4.0の実レシートを1枚推論し、非商用条件・残存情報・部分注釈の注意を明記する。全面OCR正解でないためCER等の自動評価は行わない。
5. DETR/SAM NotebookではFruitSeg30の固定Release test画像を取得し、SAMに正解マスクから得た枠をpromptとして渡す比較例を追加する。単一画像のIoUは動作確認例に限ると説明し、モデルの一般性能の評価と混同しない。
6. 過学習や長時間化を避ける固定seedのサンプル上限を設け、train/validation/test間の混入を避ける。評価指標が低い・負の値でも、Notebookを失敗扱いにせず実測結果として表示する。
7. Colab起動リンク、固定commit、環境要件、権利・データ上の限界を記し、Notebook JSON・コード構文・既存ネットワーク不要テストを検証する。

受け入れ条件：分類と回帰の両方で、登録済み固定Releaseデータの明示取得から、trainでの学習、validation/testでの分離評価、未見サンプルの推論までを追える。OCRとSAMは権利・注釈の範囲を説明した上で公開実データ画像を推論に渡す。分類Estimatorと回帰Estimatorの実APIを使い、異なるtaskのラベル・単位を混同しない。実Colabで実行していない場合は未検証として記録する。

進捗：Notebook実装・構文検査・ネットワーク不要テストまで完了。classification_v1、ResNet回帰、OCR実レシート、FruitSeg30/SAMのColab手順を追加・更新。Colabログでclassification_v1のpip installコマンドに閉じ引用符がない問題が分かり、修正を追加。全Notebookのinstallコマンド引用符も確認する。Python 3.13テスト79件成功（任意依存不足で16件skip）。データReleaseの実ダウンロード、ResNet学習、PaddleOCR実レシート推論、SAM実データIoUはColabで未実行。

### 今回の作業単位：利用者自身の画像をColab・ローカルで使う導線

対象仕様：5.4、6、7。モデルAPIはローカルのファイルパスとPillow Imageを受け取れるが、利用者がColabへ自分の画像を持ち込む具体例が不足している。追加の画像変換やプロジェクトへの複製を求めず、基本入力形式のまま利用できる手順を用意する。

順序：
1. 仕様0.12にローカル画像とColabへ明示アップロードした画像の扱い、外部への自動送信をしない境界を記録する。
2. クイックスタートにローカルパスとColabアップロードの短い例を加え、どちらも同じAPIへ渡すことを示す。
3. 固定commitで動くColab検出Notebookに任意画像のアップロード手順を追加する。合成画像の動作確認も選べるようにし、SAMの入力枠を画像サイズから決める。
4. Notebook JSONとコードセル構文、ローカルのネットワーク不要テストを確認する。実Colabでの画像アップロード・推論・表示は実際に実行した場合だけ検証済みにする。

受け入れ条件：利用者が画像ファイルを選び、画像をライブラリ形式に変換する手作業なしで、推論APIに渡せる。入力画像をリポジトリへ保存せず、Colab外への送信をライブラリが自動実行しない。特定の画像や課題に用途を限定しない。

進捗：完了（ローカル実装・構文確認まで）。ローカル画像/Colabアップロードの例と、アップロードまたは合成画像を選べるDETR/SAM・SDXL Notebookを追加。SAMの枠を画像寸法に連動させた。Colab実行での確認が残る。

### 作業単位：データ形式とモデル入力の対応表

対象仕様：3.2、4.1〜4.4。コードだけでデータを`get()`した後にモデルへ渡す形が分かりにくいため、公開データごとの保存形式・`DatasetBundle`の操作・対応するモデル入力を照合する。

順序：
1. 公開中のデータカタログからID・task・kind・split・画像/注釈形式を列挙する。
2. `to_df()`、`to_torch_dataset()`、個別フィールドを確認し、取得後に利用できる形を分類する。
3. ResNet、OCR、検出、SAM、画像生成が実際に受け取る型と、返却型を対応づける。
4. 変換が存在する箇所、利用者の手作業、現状仕様で未対応の組み合わせを区別した表を作る。未実装のAPIは紹介しない。

受け入れ条件：公開中の各データについて、取得API・内容確認方法・タスク別レコード・対応モデル入力が分かる。分類・回帰・検出・領域分割・OCRの非対応機能を学習可能と誤認させない。

進捗：完了。`datasets.list_tasks()`と`list_available()`で生徒向け22件を再集計し、`to_df()`・`to_torch_dataset()`、ResNet、OCR、DETR、SAM、SDXLの入出力を実装と照合。`docs/data-model-compatibility.md`に全22件のタスク別形式、接続例、非対応範囲を記録した。対応表はソース監査であり、データ全量の再監査ではない。

### 作業単位：推論結果の共通描画・表示・保存

対象仕様：5.3、6、7。検出・OCR・領域分割の予測結果を元画像へ重ねる処理を、初心者が利用できるAPIとして追加する。

順序：
1. 仕様0.10へ画像と結果型、合成後画像、表示・保存の契約を先に追加した。
2. 画像パスまたはPillow Imageを受け、入力や結果を変更せずPillow Imageを返す描画APIを実装する。
3. OCRポリゴンと文字、検出bbox・ラベル・score、SAMマスク、検出とSAMの組を描画し、画像サイズ・座標・mask形状を検査する。
4. Notebook表示とファイル保存を追加依存を機能呼び出し時にだけ使って実装する。SDXLのPillow出力もそのまま表示できるようにする。
5. 合成fixtureによるネットワーク不要テストで全結果型、入力非変更、保存先を検証し、API説明と利用例を更新する。

受け入れ条件：学生が自分でmatplotlibの描画コードを組まずに、OCR・検出・SAMの結果を元画像と確認できる。描画結果をPillow Imageとして後続処理へ渡すか、指定先へ保存できる。表示・保存は明示操作でのみ行い、SAMの品質予測値を確率として表現しない。

進捗：完了。`cvlesson.display.render/show/save`を追加。OCR文字枠、DETR bbox、SAM半透明mask、DETR+SAM結果を合成し、Pillow Image返却・Notebook表示・指定パス保存に対応。ネットワーク不要テストを含む79件成功（5件skip）。Colabでの表示と各OSの日本語フォント表示は未確認。

### 作業単位：画像入力・汎用例・導入案内をそろえる

対象仕様：3、4、5、6、7。現状の画像入力型を再確認し、初心者が手元画像・データ画像を扱う例と、目的別に選べる導入案内を整える。例は基本操作を示す短い雛形とし、特定データや課題に用途を限定しない。

順序：
1. 各機能が受け取るパス、Pillow Image、NumPy型を実装とバックエンド仕様で確認する。
2. 利用者が扱いやすく、安全性と既存API互換性を保てる共通入力を決める。API拡張が必要な場合は実装前に仕様書を更新する。
3. データ選択、サンプル確認、分類・回帰、OCR・検出・領域分割、画像生成を網羅する汎用最小例を用意する。具体的なデータIDは差し替え可能と示し、能力外の用途を例で限定しない。
4. インストール案内の先頭に、PyPI公開前の開発checkoutと機能ごとの選択表を置く。PyTorch/PaddlePaddleのCPU/GPU別手順、環境分離、GPU確認の詳細は保つ。
5. 文書・Notebookのコードセルを構文確認し、APIの入力形式と既存のネットワーク不要テストを検証する。

受け入れ条件：画像入力型が機能ごとに明示され、対応追加後はパスとPillow Imageの扱いが一貫する。短い例はデータ取得・入力・実行・出力の基本を示し、特定の用途に固定しない。インストール入口から利用者が目的のextraとCPU/GPU準備へ進める。未公開のPyPI packageをインストール可能と案内しない。

進捗：ResNet分類・回帰の学習/予測、DETR、SAM、OCRで画像パスとPillow Imageを受け取れるようにした。OCRは内部一時PNGを推論後に削除し、`ocr` extraへPillowを追加。NumPy画像は非対応としてエラーを明確化。`docs/quickstart.md`を題材を固定しない形で追加し、READMEをカタログから選ぶ流れに変更。`docs/installation.md`冒頭に目的別の導入表を追加。ネットワーク不要テスト79件成功（5件skip）、Pillow/NumPyを一時領域だけに入れて入力・一時ファイル削除・表示のテストを実施。Colabでの新画像入力・表示、実モデル推論は未確認。インストールと例の導線は更新済み。

## 今回の作業単位：空画像・翌日天気データを利用可能にし、生成Notebookの固定版ずれを修正

対象仕様：3.1〜3.3、4.4、5.1、6、7。空画像・翌日天気データを成果物Release、registry、ライブラリAPIの順に統合し、SDXL/LoRA Notebookで起きた`capabilities_ja`のKeyErrorを解消する。

事前確認：
- データartifact Releaseは公開済み。GitHubから再取得したファイルは10,014,277 bytes、SHA-256 `c438ca3444bf72773d4a7bb430ed3f20885db8fbb0fd5d3f00ee7727149564e0`で一致。
- 成果物registry等を含むCV_data_artifacts PR #49はmainへマージ済み。ライブラリ登録PR #64は本ブランチ（PR #63のhead）へマージ済み。
- 生成NotebookはCV_data固定commit `635fa30db261ae5b3d43ab87c9e5f9e66a78bd1a`をインストールしていた。この版の`loras.list_models()`は`capabilities_ja`を返さない。PR #63の現行コードcommit `940ae09babebc698563b7cf3a35bd842840388f5`では当該項目を返すことを確認した。

順序：
1. PR #49の成果物manifest・権利記録・台帳と、Release assetの固定URL/SHAを確認して成果物側を統合する。
2. 生成Notebookのインストール参照を、`capabilities_ja`を含む完全な40桁commitへ更新する。見出し・授業順・生成コードは変更しない。
3. NotebookのJSONとセル構文・固定参照を確認し、開発進捗へ原因と修正を記録する。SDXL実行はColab T4で行う。
4. PR #64をこのPRのbase branchへ取り込み、成果物データ/APIとNotebook修正を同じライブラリ変更としてmain向けPR #63から公開する。
5. 変更対象のPRレビュー状態とCI結果を確認してから統合し、最終状態を開発計画・進捗へ記録する。

受け入れ条件：成果物registryとライブラリが同一固定URL・SHAを参照し、マージ後に`datasets.get("sky_weather_next_day")`で取得できる。Notebookの指定commitで`loras.list_models()`が`capabilities_ja`を含み、表示セルがKeyErrorなしで実行できる。GPU実生成を行っていない場合はColab未確認と明記する。

進捗：CV_data_artifacts PR #49をmainへマージ済み。Release assetを再取得してサイズ・SHA一致を確認済み。LoRA一覧の`capabilities_ja`を含まない古いcommitをNotebookが固定していた原因を特定し、`940ae09babebc698563b7cf3a35bd842840388f5`へ更新しました。CV_data PR #64のデータ・API登録はPR #63のhead branchへマージ済みです。ColabでのSDXL実生成とSky-weatherデータ取得は、PR #63を統合後に未確認として案内します。


## 今回の作業単位：分類Notebookの`predict_proba()`型不一致を修正

対象仕様：4.1、7。`_predict_values()`はNumPy配列を返す一方、`predict_proba()`がTensorを想定する`torch.softmax()`へそのまま渡し、ColabでTypeErrorになった。既存のscikit-learn風Estimator APIの不具合として修正する。

順序：
1. 仕様4.1の出力層学習と`fit/predict/score`中心の呼び出し方を確認する。仕様変更は不要な不具合修正とする。
2. `predict_proba()`へ渡す前にNumPy logitsをTorch Tensorへ変換し、返り値を既存の確率目安のNumPy配列形式で保つ。
3. ネットワーク・モデル重みを使わず、NumPy形式のlogitsがsoftmaxに渡り、各行が正規化されるテストを追加する。
4. 分類・回帰Estimatorと基盤モデルAPIの呼び方を、実装と説明文書から短い対比で提示する。
5. 全ユニットテスト、Notebook検査、差分を確認する。Colab実画像で再実行していない部分は未確認と記録する。

受け入れ条件：Colabログの`softmax input must be Tensor, not numpy.ndarray`を修正し、`predict_proba()`が形状`(サンプル数, クラス数)`の行ごとに正規化された確率目安を返す。既存の分類・回帰のscikit-learn風Estimator APIとOCR/vision/generationの用途別APIを混同させない。

進捗：`predict_proba()`でNumPy logitsを`torch.as_tensor()`に変換してからsoftmaxへ渡す修正を実装。外部モデルを使わない型変換・確率行和のテストを追加。分類・回帰EstimatorとOCR/DETR/SAM/SDXLの呼び出し方をクイックスタートへ追記し、確率配列の形状と意味を文書化。Python 3.13で全85テスト成功（16件skip）、`git diff --check`成功。ユーザーがColab分類Notebookと回帰Notebookの正常動作を確認済み。他の機能のColab再確認は未完了。

## 今回の作業単位：Notebookのケアレスミス検査とMatplotlib日本語表示

対象仕様：5.1、6、7。分類Notebookのインストール行で閉じ引用符が欠けた不具合をきっかけに、全Notebookの変数・実行順・構文・インストール指定を再点検し、ライブラリ自身が作るMatplotlib図を日本語表示できるようにする。

順序：
1. 仕様0.13に、Matplotlibの日本語フォント自動設定、機能別依存、Notebook公開前の静的検査要件を記録する。
2. この計画へ、全Notebook監査、再発防止の自動検査、`display` extraへの`japanize-matplotlib`追加を記録する。
3. すべての配布Notebookを解析し、JSON/Python構文、未定義名、セル実行順、`%pip install`の引用符と固定参照を確認する。誤りは最小限に修正し、既存Notebookの見出し・記入欄・授業順を保つ。
4. `DatasetBundle.show_examples()`で日本語設定を遅延適用する。フォント名のrcParams設定だけに依存せず、IPAexGothicの実ファイルを`FontProperties`でタイトル・注釈へ明示し、依存案内とテストをそろえる。
5. ネットワーク不要テスト、Notebook全件検査、パッケージメタデータ、差分を確認する。

受け入れ条件：全Notebookのセル構文と静的変数検査が通り、導入セルからimportまでの順序が正しく、pip行の引用符・固定参照に誤りがない。ライブラリのMatplotlib出力は`display` extra導入時に日本語フォントを自動設定し、コアimportやMatplotlibを使わない機能では日本語化依存を読み込まない。Colab実行をしていないものは未検証と記録する。

進捗：全配布Notebookを調べ、分類Notebookの未定義`df`を`frame`へ修正。標準ライブラリだけでNotebook JSON・セル構文・セル間グローバル名・pip引用符・CV_data Git URLの40桁固定参照・install前のimportを確認するテストを追加。`display` extraに`japanize-matplotlib`を追加し、`show_examples()`内で描画時だけ日本語フォント設定を適用。`display`にDataFrame依存も含め、表示導線の追加指定を減らした。Python 3.13で全84テスト成功（16件skip）、Notebook検査3項目成功、`git diff --check`成功。Colab画面でGlyph警告と日本語の豆腐表示を確認。IPAexGothicフォントファイルをタイトル・注釈へ明示する実装とmock testを追加し、関連10テスト成功。完全な描画依存がこの環境になく、実字形のレンダリングと修正版のColab再実行は未確認。ruff/pyflakesの一時導入はネットワークDNS制限でできなかったため、標準ライブラリ検査で確認。

## 今回の作業単位：初心者向けの導入・データ・推論体験を改善

対象仕様：1、3、4、5、6、7。ColabでOCR CPUとDETR/SAM T4の実モデル推論を確認済み。初回インストールから入力・結果確認・データ利用までの使いやすさを改善する。

改善計画：[利用しやすさ改善計画](usability-plan.md)。対象は導入方法、課題からのデータ選択、データ形式とモデル入力の接続、各モデルの出力表示、課題解決例、実環境での再現確認。

順序：
1. 実測済み環境・API・データ形式をコードと文書から棚卸しし、現状説明の食い違いを直す。まず`docs/installation.md`と`docs/vision.md`のDETR/SAM確認状況を更新する。
2. 初心者の利用導線を、CPUローカル・Colab CPU・Colab T4と機能別extraごとに整理する。PyPI公開前後のインストールコマンドを区別する。
3. `DatasetBundle`の各task形式とモデルAPIを対応表にし、取得後のサンプル表示、画像・ラベル・注釈へのアクセス、モデル入力までの変換手順を確認する。
4. APIの入力型と戻り値を機能横断で比較し、パス変換・結果の可視化・保存に必要な最小の共通体験を設計する。新APIが仕様にない場合は仕様書を先に更新する。
5. 課題選択から実行・結果確認までを通す短い例と、各taskの1機能Notebookを用意する。
6. 既存の単体テストに加え、新規環境・Colabでの主要フローを確認し、対応環境と限界を記録する。

受け入れ条件：機能ごとの導入選択が明確で、掲載データの取得から内容確認・タスク形式へのアクセス方法が分かり、画像入力からモデル結果の確認までのコードが簡潔で一貫する。ライセンス・データ形式・モデル出力の意味・GPU明示選択・遅延取得を維持する。実測していない動作は確認済みと書かない。

進捗：仕様0.12へ利用者自身の画像を使う要件を追加。クイックスタートにローカルパス/Colabアップロードを追記し、DETR/SAM Notebookはアップロードまたは合成画像を選べる形に更新。SAMの矩形入力を画像サイズに合わせた。今回、分類Notebookを独自CNNから`ResNetClassifier`へ変更し、登録済みトマト画像でtrain/validation/test・推論を確認可能にした。LeFood-Set用`ResNetRegressor` Notebookを追加。OCR Notebookに非商用条件を明記した公開実レシート推論、DETR/SAM NotebookにFruitSeg30 test画像と正解マスク比較を追加。SDXL/LoRA Notebookに任意の利用者画像を使う選択を加えた。全NotebookのJSON・コード構文、`git diff --check`、Python 3.13テスト79件成功（16件は任意依存不足でskip）を確認。Colab上での新しいデータ取得・学習・推論・実画像表示は未確認。

### 今回の作業単位：分類・回帰・推論APIを実データで確認するNotebook

対象仕様：3.2、4.1〜4.3、5.4、6、7。既存の分類Notebookは独自CNNを学習しており、提供APIのResNet分類Estimatorを検証していない。実データを使う分類・回帰の学習/分離評価と、OCR/SAM基盤モデルの実画像推論を確認するColab手順を整える。

順序：
1. 仕様・データ説明・コードから分類用`tomato_leaves`と回帰用`lefood_set`の固定版、権利表示、列名、split、ターゲット単位を確認する。データartifactは既存の固定取得APIを使い、Notebookへ複製しない。
2. `notebooks/cv/classification_v1.ipynb`の見出し・授業順・記入欄を保ち、独自CNN部分をResNetClassifierの`fit/predict/predict_proba/score`を使う実データ例へ更新する。
3. Colab用にLeFood-SetのResNetRegressor Notebookを追加し、画像ペアでの学習、validation/testのR²、実測値と予測値の比較を含める。
4. OCR NotebookではCC BY-NC 4.0の実レシートを1枚推論し、非商用条件・残存情報・部分注釈の注意を明記する。全面OCR正解でないためCER等の自動評価は行わない。
5. DETR/SAM NotebookではFruitSeg30の固定Release test画像を取得し、SAMに正解マスクから得た枠をpromptとして渡す比較例を追加する。単一画像のIoUは動作確認例に限ると説明し、モデルの一般性能の評価と混同しない。
6. 過学習や長時間化を避ける固定seedのサンプル上限を設け、train/validation/test間の混入を避ける。評価指標が低い・負の値でも、Notebookを失敗扱いにせず実測結果として表示する。
7. Colab起動リンク、固定commit、環境要件、権利・データ上の限界を記し、Notebook JSON・コード構文・既存ネットワーク不要テストを検証する。

受け入れ条件：分類と回帰の両方で、登録済み固定Releaseデータの明示取得から、trainでの学習、validation/testでの分離評価、未見サンプルの推論までを追える。OCRとSAMは権利・注釈の範囲を説明した上で公開実データ画像を推論に渡す。分類Estimatorと回帰Estimatorの実APIを使い、異なるtaskのラベル・単位を混同しない。実Colabで実行していない場合は未検証として記録する。

進捗：Notebook実装・構文検査・ネットワーク不要テストまで完了。classification_v1、ResNet回帰、OCR実レシート、FruitSeg30/SAMのColab手順を追加・更新。Colabログでclassification_v1のpip installコマンドに閉じ引用符がない問題が分かり、修正を追加。全Notebookのinstallコマンド引用符も確認する。Python 3.13テスト79件成功（任意依存不足で16件skip）。データReleaseの実ダウンロード、ResNet学習、PaddleOCR実レシート推論、SAM実データIoUはColabで未実行。

### 今回の作業単位：利用者自身の画像をColab・ローカルで使う導線

対象仕様：5.4、6、7。モデルAPIはローカルのファイルパスとPillow Imageを受け取れるが、利用者がColabへ自分の画像を持ち込む具体例が不足している。追加の画像変換やプロジェクトへの複製を求めず、基本入力形式のまま利用できる手順を用意する。

順序：
1. 仕様0.12にローカル画像とColabへ明示アップロードした画像の扱い、外部への自動送信をしない境界を記録する。
2. クイックスタートにローカルパスとColabアップロードの短い例を加え、どちらも同じAPIへ渡すことを示す。
3. 固定commitで動くColab検出Notebookに任意画像のアップロード手順を追加する。合成画像の動作確認も選べるようにし、SAMの入力枠を画像サイズから決める。
4. Notebook JSONとコードセル構文、ローカルのネットワーク不要テストを確認する。実Colabでの画像アップロード・推論・表示は実際に実行した場合だけ検証済みにする。

受け入れ条件：利用者が画像ファイルを選び、画像をライブラリ形式に変換する手作業なしで、推論APIに渡せる。入力画像をリポジトリへ保存せず、Colab外への送信をライブラリが自動実行しない。特定の画像や課題に用途を限定しない。

進捗：完了（ローカル実装・構文確認まで）。ローカル画像/Colabアップロードの例と、アップロードまたは合成画像を選べるDETR/SAM・SDXL Notebookを追加。SAMの枠を画像寸法に連動させた。Colab実行での確認が残る。

### 作業単位：データ形式とモデル入力の対応表

対象仕様：3.2、4.1〜4.4。コードだけでデータを`get()`した後にモデルへ渡す形が分かりにくいため、公開データごとの保存形式・`DatasetBundle`の操作・対応するモデル入力を照合する。

順序：
1. 公開中のデータカタログからID・task・kind・split・画像/注釈形式を列挙する。
2. `to_df()`、`to_torch_dataset()`、個別フィールドを確認し、取得後に利用できる形を分類する。
3. ResNet、OCR、検出、SAM、画像生成が実際に受け取る型と、返却型を対応づける。
4. 変換が存在する箇所、利用者の手作業、現状仕様で未対応の組み合わせを区別した表を作る。未実装のAPIは紹介しない。

受け入れ条件：公開中の各データについて、取得API・内容確認方法・タスク別レコード・対応モデル入力が分かる。分類・回帰・検出・領域分割・OCRの非対応機能を学習可能と誤認させない。

進捗：完了。`datasets.list_tasks()`と`list_available()`で生徒向け22件を再集計し、`to_df()`・`to_torch_dataset()`、ResNet、OCR、DETR、SAM、SDXLの入出力を実装と照合。`docs/data-model-compatibility.md`に全22件のタスク別形式、接続例、非対応範囲を記録した。対応表はソース監査であり、データ全量の再監査ではない。

### 作業単位：推論結果の共通描画・表示・保存

対象仕様：5.3、6、7。検出・OCR・領域分割の予測結果を元画像へ重ねる処理を、初心者が利用できるAPIとして追加する。

順序：
1. 仕様0.10へ画像と結果型、合成後画像、表示・保存の契約を先に追加した。
2. 画像パスまたはPillow Imageを受け、入力や結果を変更せずPillow Imageを返す描画APIを実装する。
3. OCRポリゴンと文字、検出bbox・ラベル・score、SAMマスク、検出とSAMの組を描画し、画像サイズ・座標・mask形状を検査する。
4. Notebook表示とファイル保存を追加依存を機能呼び出し時にだけ使って実装する。SDXLのPillow出力もそのまま表示できるようにする。
5. 合成fixtureによるネットワーク不要テストで全結果型、入力非変更、保存先を検証し、API説明と利用例を更新する。

受け入れ条件：学生が自分でmatplotlibの描画コードを組まずに、OCR・検出・SAMの結果を元画像と確認できる。描画結果をPillow Imageとして後続処理へ渡すか、指定先へ保存できる。表示・保存は明示操作でのみ行い、SAMの品質予測値を確率として表現しない。

進捗：完了。`cvlesson.display.render/show/save`を追加。OCR文字枠、DETR bbox、SAM半透明mask、DETR+SAM結果を合成し、Pillow Image返却・Notebook表示・指定パス保存に対応。ネットワーク不要テストを含む79件成功（5件skip）。Colabでの表示と各OSの日本語フォント表示は未確認。

### 作業単位：画像入力・汎用例・導入案内をそろえる

対象仕様：3、4、5、6、7。現状の画像入力型を再確認し、初心者が手元画像・データ画像を扱う例と、目的別に選べる導入案内を整える。例は基本操作を示す短い雛形とし、特定データや課題に用途を限定しない。

順序：
1. 各機能が受け取るパス、Pillow Image、NumPy型を実装とバックエンド仕様で確認する。
2. 利用者が扱いやすく、安全性と既存API互換性を保てる共通入力を決める。API拡張が必要な場合は実装前に仕様書を更新する。
3. データ選択、サンプル確認、分類・回帰、OCR・検出・領域分割、画像生成を網羅する汎用最小例を用意する。具体的なデータIDは差し替え可能と示し、能力外の用途を例で限定しない。
4. インストール案内の先頭に、PyPI公開前の開発checkoutと機能ごとの選択表を置く。PyTorch/PaddlePaddleのCPU/GPU別手順、環境分離、GPU確認の詳細は保つ。
5. 文書・Notebookのコードセルを構文確認し、APIの入力形式と既存のネットワーク不要テストを検証する。

受け入れ条件：画像入力型が機能ごとに明示され、対応追加後はパスとPillow Imageの扱いが一貫する。短い例はデータ取得・入力・実行・出力の基本を示し、特定の用途に固定しない。インストール入口から利用者が目的のextraとCPU/GPU準備へ進める。未公開のPyPI packageをインストール可能と案内しない。

進捗：ResNet分類・回帰の学習/予測、DETR、SAM、OCRで画像パスとPillow Imageを受け取れるようにした。OCRは内部一時PNGを推論後に削除し、`ocr` extraへPillowを追加。NumPy画像は非対応としてエラーを明確化。`docs/quickstart.md`を題材を固定しない形で追加し、READMEをカタログから選ぶ流れに変更。`docs/installation.md`冒頭に目的別の導入表を追加。ネットワーク不要テスト79件成功（5件skip）、Pillow/NumPyを一時領域だけに入れて入力・一時ファイル削除・表示のテストを実施。Colabでの新画像入力・表示、実モデル推論は未確認。インストールと例の導線は更新済み。

## 今回の作業単位：SAMスコアの範囲を誤って固定したColab確認を修正

対象仕様：4.3、7。ユーザーのColab T4ログでDETR推論が成功し、SAMモデルの取得・読込とマスク形状・bool型の確認も通過したが、Notebookの`0 <= score <= 1`だけが失敗した。SAMのIoU品質ヘッドは範囲を保証する確率出力ではないため、仕様と確認コードを合わせる。

順序：
1. 仕様書へSAMスコアが実IoU・確率ではなく、0〜1範囲を保証しない予測値であることを明記する。
2. API説明・Colab Notebookのスコア説明を直し、有限数であることのみ検証する。
3. ネットワーク不要テストで0〜1外のスコア値を保持することを確認する。
4. Notebook構文と全テストを確認し、固定commitを更新して作業ブランチへ反映する。

受け入れ条件：SAMスコアが0〜1外でもAPI・Notebookが誤って失敗しない。スコアを確率または実測IoUと誤認しない説明が仕様・利用者文書・Notebookで一致する。

進捗：仕様0.9.1へ変更理由を記録。DETRは合成画像中の`kite`を0.706で検出。SAMのモデル重み取得、boolマスク、重ね合わせ表示をユーザーのColab T4で確認。スコア範囲assertionだけが誤っていたため、APIは未加工の品質予測値を返す仕様を文書化し、Notebookは有限数を確認するよう修正。ネットワーク不要テスト69件成功（7件skip）、Notebook JSON/Python構文と`git diff --check`成功。実データでの精度評価とCPU・他環境の実行は未確認。

## 今回の作業単位：DETR・SAM Colab検証前のHub依存競合を解消

対象仕様：4.3、5.1、5.2、7。OCR動作確認後の次の実環境検証として、Colab T4でDETR・SAMの取得と推論を行う。事前確認で`vision` extraもHugging Face Hubを`<1`に制限しており、Colab既存のTransformersが要求するHub 1.xをダウングレードする可能性を確認した。

順序：
1. `vision` extraのHub上限を`<3`へ変更し、`ocr`・`diffusion`と同じくHub 1.xを許容する。
2. 依存メタデータのテストとインストール案内を更新する。
3. Colab Notebookのコードを今回の固定commitに更新し、JSON・コードセル構文・依存指定を検査する。
4. Python 3.13ネットワーク不要テストを実行し、ブランチへ反映する。
5. 利用者がT4 Notebookを実行した結果を受け、DETR、SAM、GPU連携の実測状況を記録する。

受け入れ条件：`vision` extraがHub 1.xを不必要に下げず、固定revisionのモデルを明示読込するColab T4確認Notebookが更新される。モデル実取得とGPU推論はColab結果を得た範囲だけを検証済みとする。

進捗：Colab Notebookを点検し、`vision` extraのHub `<1`がColabのTransformersと競合し得ることを特定。Hub `<3`へ変更し、依存メタデータテストと利用案内を更新。Python 3.13で全69テスト成功（7件skip）、Notebook JSON・Pythonセル構文・`git diff --check`も成功。Notebookを固定commit `6af0bfbe2cd1b5e75cd59d407135a0f9c4355008`に更新。Colab T4でのDETR/SAM実機テストは未実施。

## 今回の作業単位：OCR extraのColab依存競合と誤案内を修正

対象仕様：4.2、5.1、5.2。ColabログでPaddleOCR 3.1.0がPaddleX 3.1.4とともにLangChain 1.x系を解決し、PaddleXの旧`langchain.docstore`参照でOCR importが失敗することを確認。また、OCR extraの`huggingface_hub<1`がColab既存のTransformers/Diffusersと競合し、依存不整合を報告している。

順序：
1. `ocr` extraでPaddleOCR 3.1系が要求するLangChainを1.0未満に制約し、既存のLangChain API依存との不整合を防ぐ。
2. OCR用Hugging Face Hub上限を他のモデル機能と揃え、Colab既存パッケージのHub 1.xを不要にダウングレードしない。
3. PaddleOCR本体の欠落と、内部依存のimport失敗を区別して、原因に合う`OCRError`を返す。
4. OCR導入文書・Colab Notebookに、既存ランタイムでの対処と再起動手順を反映する。
5. 依存メタデータ、遅延import、エラー表示、Notebook構文のネットワーク不要テストを実行する。

受け入れ条件：`langchain.docstore`を含む内部`ModuleNotFoundError`を「paddleocr未導入」と誤表示しない。`ocr` extraの依存指定が互換LangChainとHugging Face Hub 1.xを許容する。Colab利用者が依存の再導入・ランタイム再起動を行う方法が明記される。

進捗：貼付ログから、PaddleOCR 3.1.0がPaddleX 3.1.4経由でLangChain 1.xを導入し、PaddleX内の旧`langchain.docstore`参照で失敗すること、およびHub 0.xへのダウングレード・Requests 2.34への更新がColab既存依存と競合することを確認。`ocr` extraにLangChain `<1`、Hub `<3`、Requests `<2.33`の制約を設定。OCR未導入と内部依存エラーを別の案内にし、OCR導入文書とNotebookを更新。Python 3.13で全69テスト成功（7件skip）、`git diff --check`成功。ユーザーがColab CPUで実行し、`TOTAL 1280 JPY`を1行、信頼度0.993、四点座標付きで返すことを確認。合成した英数字画像でのsmoke test完了。日本語実画像の認識品質、GPU、他OSでの実機確認は未実施。

## 今回の作業単位：ColabのOCR smoke testで古いcvlessonを検出・更新

対象仕様：4.2、5.1、7。ユーザーのColab出力に旧版OCRコードが現れ、既定名`PP-OCRv5_server_det`とローカルのmobileモデルの不一致を確認した。新しい固定コードを確実に使い、古いimport済みモジュールを見分けられるようにする。

順序：
1. 固定commit `9da8f480bf6bdc9c834a5fe92f371939ad45214b`の`ocr.py`がモデル名を明示し、`lang`/`ocr_version`を渡さないことを確認する。
2. Notebookの依存インストール後に、依存を変えずライブラリ本体だけを固定commitから再インストールする手順を加える。
3. 既にimport済みの古いソースを検出し、Colabランタイムの再作成・Notebook再読込を促すチェックを追加する。
4. Notebook構文とネットワーク不要テストを確認し、PR #63を更新する。

受け入れ条件：OCR smoke testは互換修正commitのコードを使い、旧コードがロードされていたらモデル取得前に原因と復旧方法を示す。HF_TOKENは公開モデル利用に必須ではない旨を注記する。

進捗：Colabログの`lang`/`ocr_version`警告とserver/mobileのモデル名不一致から旧`cvlesson.ocr`が動いていることを特定。HF_TOKEN警告は別件で、公開モデル利用にはtoken不要。Notebookで依存導入後にライブラリ本体を固定commitからforce-reinstallし、ロードソースにmobileモデル名がない場合はランタイム再作成を促す検査を追加。HF_TOKEN警告の説明も記載。Python 3.11〜3.13で各67テスト成功（各7件skip）、Notebook JSON/コードセル構文と`git diff --check`成功。Colab再実行はこれから。

## 今回の作業単位：データ・モデルの使用例を非限定表現へ統一

## 今回の作業単位：OCR依存の互換性修正と機能別導入

対象仕様：0.9、4.2、5.1、5.2。Colabで発生した`PaddlePredictorOption`初期化エラーを修正し、OCRの依存はOCR機能を選んだ時だけ導入・importされる形を保つ。

順序：
1. PaddleOCR 3.1系とPaddleXの公式互換範囲を確認し、仕様書へ依存系列、PaddlePaddleの環境別導入、遅延import、自動pip installをしない方針を記録する。
2. 開発計画へ、依存pin・PaddleOCR初期化引数・Notebookの導入説明・テストの作業と受け入れ条件を記録する。
3. `ocr` extraにPaddleX 3.1互換範囲を追加する。PaddlePaddle本体はCPU/GPU・OSに応じて別途導入する仕様を維持する。
4. OCR既定モデル名を明示し、モデル名/ディレクトリ指定と同時に無視される`lang`・`ocr_version`引数をPaddleOCRへ渡さない。Colab Notebookから利用者向けに不要な`import paddle`を除く。
5. 日本語の導入案内、互換制約、欠落依存時の案内を整合させ、ネットワーク不要テスト・wheel・Notebook構文を確認する。

受け入れ条件：PaddleOCR 3.1系とPaddleX 3.1系が依存解決で選ばれ、Colabで報告された互換性不一致を避けられる。コアimportとOCR以外の機能はPaddle系を読み込まず、`ocr.load()`が必要な依存だけ遅延importする。利用者が`import paddle`を個別に書かずに使える。CPU/GPU用PaddlePaddleは対応環境に合う導入コマンドを明示し、ライブラリが実行中にpip installしない。

進捗：一次情報を確認。PaddleOCR 3.1.xはPaddleX 3.1系と組み合わせる必要があり、3.2系APIを読み込むと今回の例外が起こる。仕様0.9と本計画を先に更新。`ocr` extraにPaddleX互換範囲を指定し、PaddleOCRへ固定モデル名を渡して`lang`/`ocr_version`の無視警告を除去。OCR Notebookの直接`import paddle`を外し、導入・遅延読み込みの説明を更新。Python 3.11〜3.13で各67テスト成功（各7件skip）、Notebook JSON/コードセル構文、`git diff --check`成功。Colab実環境での再確認は未実施。

## 前回の作業単位：データ・モデルの使用例を非限定表現へ統一

対象仕様：0.8、3.1、4.4、6、7。データとモデルの能力・内容・形式を主に説明し、課題での使用例は候補例として示す。ライセンス条件、データの構成上の制約、モデルの技術的限界は明確に残す。

順序：
1. 仕様書へ使用例を用途制限と誤読させない要件を追記する。
2. 生徒向けデータカタログ、LoRAカタログ、モデル説明、README、ガイド、Notebookの説明文を横断確認する。
3. 固定的な「この課題に使う」説明を「できること」と「使用例」に分ける。実際の権利条件・技術的限界は削らない。
4. 文字列検索とドキュメント差分確認を行い、用途例が唯一の使い道のように読める記述を残さない。

受け入れ条件：データ・モデルごとに能力・内容が分かり、使用例は複数の題材に応用できる例として読める。法的な利用条件や、モデル・ラベル・形式が実際に持つ限界は正確に維持される。

進捗：仕様0.8へ改訂し、生徒向け22データのAPI説明、個別データ説明、LoRAカタログ、README、画像生成ガイド、AI改造ガイド、Colab生成Notebookを更新。能力・内容と使用例を分け、例が用途を限定しない旨を明記した。権利条件・技術上の制約は維持しつつ、素材カテゴリしか持たないデータに不要な用途制限があった記述を修正。旧`use_case_ja`参照がないこと、Notebook JSON、`git diff --check`を確認。ネットワーク不要テストはPython 3.11・3.12・3.13で各67件成功（各7件skip）。Python 3.9は仕様対象外のため実行対象外。



## 2026-11-09 方針更新：データ優先

ユーザーの最新指示（2026-11-13）により、学習済みLoRAの目標を8件から4件へ変更した。追加候補の課題適性とモデルライセンスをダウンロード前に確認し、条件を満たす2件を固定revision・SHA-256付きで登録済み。学習元データの説明状況も分けて表示し、数合わせの候補追加は行わない。次はColabの実モデル確認へ進む。

次の優先順は、(1)既に共通artifactがあり、権利・内容確認を終えればRelease/APIに進める候補、(2)既存source manifestと部分監査がある候補、(3)新規候補の一次情報確認とする。候補ごとの現状と残作業は[データ優先候補の確認表](data-first-shortlist-2026-11-09.md)に記録する。公開済み件数と準備済み件数は別々に数え、準備済みを利用可能とは表示しない。

## 圧縮スコープと完了見込み

ユーザーの方針に合わせ、候補50件をすべて公開対象として調べ切る計画をやめる。目標は、既存のトマトに加えてデータセット20件（最低15件）、文化祭アイコンの学習素材とは別に学習済みLoRA重み4件とする。重みは再配布用に保管せず、固定した元配布元から利用者が取得する。選定後は残り候補を保留・未選定として残し、追加の全量取得や重複監査を行わない。

- 共通API、課題から選ぶ導線、外部キャッシュ、安全な固定版取得、監査形式は維持する。件数を減らすためにデータ形式別アダプタや出典・利用条件の表示を省かない。
- 最低15件、目標20件のデータセットは分類だけに偏らないよう選び、検出・領域分割を含める。既存監査・manifest・整形artifactを再利用し、新規の実体検査は選定候補に限る。
- 学習済みLoRA重みは、元配布元の固定版・固定URL・SHA-256・利用条件・基盤モデル互換性・トリガー語を登録し、利用者が明示した時だけcheckout外のキャッシュへ直接取得する。重みをPyPI・Git・CV_data_artifactsへ複製・再配布しない。
- 「完了」は、選定数を機械可読カタログに登録し、各データの権利・固定取得・内容確認・日本語説明と、各LoRA重みの固定取得・ライセンス・互換情報が揃い、ネットワーク不要テストとパッケージ確認を通した状態とする。条件未確認の項目は承認済み一覧に出さない。
- **技術作業は今日〜明日でPyPI公開候補まで仕上げることを目標にする。** 既に監査・整形済みの候補を優先すればコード・文書の残作業はおおむね1〜2日。第三者の権利者確認が必要な項目は返答時期を制御できないため、20件・4件すべての公開承認まで同じ期限で約束はできない。未解決分を承認済みと見せず、権利の通った範囲で公開候補を完成させる。
- PyPI本番公開とデータReleaseは、既存ルールに従い明示的な公開許可後に行う。

## 1. 今回の方針

`notebooks/reference/CV_10-12_v3.ipynb`はLLM講座の教材であり、CV教材の基準Notebookではない。内容・構成を変更せず、形式上の参考資料として扱う。

データ本体は開発リポジトリへ置かず、利用時に必要なものだけをリモートから取得する。再配布が認められた整形済みデータは`CV_data_artifacts`の固定タグ付きGitHub Release assetで管理し、出典・ライセンス・source manifest・artifact manifest・監査記録だけをGitで管理する。LoRA学習素材（画像・キャプション）と学習済みLoRA重みを別管理し、重みは利用者が明示的に呼び出した時に限り、固定した元配布元から取得する。重みはミラー・再配布しない。

候補調査は、次の短いゲートで進める。

1. 公式一次情報から、固定版・取得条件・ライセンス・想定課題をまとめて確認する。
2. 固定版や利用条件が不明、または課題価値が低い候補は、理由を台帳に記録してダウンロード前に保留する。
3. 続行候補はsource manifestを一度作り、ファイルID・サイズ・SHA-256を以降の検査で再利用する。
4. 実体検査は目的に合わせて「メタデータ」「代表サンプル」「全量」の範囲を先に決め、実測範囲を明記する。
5. 権利・ラベル・プライバシーの条件を通過した候補だけを共通形式へ変換する。
6. 固定Release assetとSHA-256が整った後で、取得API・課題一覧へ登録する。
7. 生徒向けNotebookは、正式一覧から実際に取得できるデータが揃ってから作る。

候補ごとに1ブランチ・1PRとし、独立した一次情報の確認は並行できる。大容量取得、同じsource manifestの再生成、既に済んだ監査の再実行は避ける。ライセンス審査を省略して速度を上げない。

技術的に取得できることだけでは、教材で使えるとは判定しない。

## 2. 2026-11-12時点のスナップショット

- 生徒向けAPIは19件です。課題接続が弱い7件を取り下げ、追加候補3件（家庭ごみ素材分類、食品包装OCR、電力量計数字OCR）のデータ監査・整形を完了しました。固定Release assetを公開し、APIを有効化しました。追加後は22件です。Obstacles Avoidance AssistanceはMendeley v1のCC BY 4.0表示と画像・bbox対応を確認し、歩道上の物体候補を人が確かめる地図の試作向けに整備しました。配布元説明は公開Roboflow画像を選定したとしていますが、個別上流ID・ライセンスは列挙していません。元JPEGとbboxは変更せず、1,250枚・1,627件です。実際の移動やアクセシビリティをモデルに判断させません。教師向けLoRA素材は`festival_icons`1件、承認済みLoRA重みは0件です。
- ChakmaLipī v6は権利確認・全量デコードと共通形式化、固定Release公開を完了しましたが、身近な課題との接続が弱いため今回、生徒向けAPIから取り下げました。成果物・監査記録は保持します。
- `tomato_leaves`：7,209枚、破損0、完全一致重複0、ラベル不一致0。標準化後はtrain 5,191 / val 577 / test 1,441。
- `festival_icons`：168枚、破損0、キャプション欠損0、完全一致重複0。分類データではなくLoRA学習素材として管理。承認済み学習済みLoRA重みは0件。
- 候補台帳は64件。取り下げ後は`candidate` 31件、`hold` 17件、`student_enabled` 16件です。生徒向けAPIは19件で、そのうち3件は候補台帳外の個別審査データです。
- `CV_data_artifacts` mainにはsource manifest 17件、artifact registry掲載11件があります。FabricSpotDefect、BDRoadSigns、Orange Fruitのsource manifest・registry登録を追加しました。PUSTのRelease assetは存在しますが、artifact registryへの登録が見当たらず、別途台帳を整合させます。
- 候補台帳の全項目を一括で`list_available()`へ加えません。選定・権利確認・固定Releaseが済んだデータだけを個別に公開します。
- 既存Notebook、`CV_sample_data`、そのRelease、タグ、配布ファイルは変更しない。
- データ本体は`CV_data`、`CV_data_artifacts`のGit履歴、PyPIへ収録しない。GitHub Release assetまたは、権利上ミラーしない大容量原本の固定された公式配布元を利用する。実際のRelease公開は許諾と明示承認後に限る。

## 2.1 現在地（2026-11-13）

- 生徒向けデータAPIは22件です。通常一覧には教師向け`festival_icons`を含めず、教師向けを含む全体では23件です。候補数と実際に取得可能な数を混同しません。
- `models`にResNet18の分類・回帰、`generation`にSDXLのtext-to-image / image-to-image、`ocr`にPP-OCRv5 mobile日本語OCR、`vision`にDETR検出とSAMプロンプト式領域分割の推論APIを実装しました。学習・追加学習の対象範囲は仕様書に記載しています。
- 学習済みLoRAは4件を固定revision・SHA-256付きで登録し、SDXL生成で明示取得・適用できます。LoRAの実モデル推論は未確認です。
- Python 3.11〜3.13でネットワーク不要テスト67件が成功（各7件skip）。wheelを構築して一時targetへインストールし、軽量importとモデル・画像バイナリ非同梱を確認。GitHub Actionsはvision API追加の`56bd58f`とSAM互換修正の`a7bc2c5`で成功しました。
- PaddleOCR、DETR、SAMの固定モデル実取得・CPU/GPU推論、Colab T4での実環境確認は未実施です。これらは該当環境で確認するまで「実装済み」と「実環境検証済み」を分けて扱います。
- Colab向けのDETR/SAM T4 Notebook、OCR CPU Notebook、SDXL＋4 LoRAの画像生成Notebookを作成しました。Colabでの実行は未確認です。
- 作業ブランチとレビュー提案：[PR #63](https://github.com/708san/CV_data/pull/63)。mainへは直接マージしていません。

## 3. データ保管と取得の運用

- Gitにはコード・テキストmanifest・ライセンス記録・監査reportのみを置く。Git LFSもデータ保管先には使わない。
- `CV_data_artifacts`のRelease assetは、再配布条件が確認でき、整形済み配布物をこちらで保つ必要があるデータに限る。source manifestの存在は画像の再配布許諾を意味しない。
- 大きく未加工のLoRA画像素材は、ライセンス条件に従い固定版の公式配布元を直接参照する。取得時にサイズとSHA-256を検証できる場合は必ず固定する。取得条件が固定できないものは正式APIへ登録しない。
- `cvlesson`は利用者がデータ取得APIを呼んだ時だけダウンロードする。既定キャッシュは`XDG_CACHE_HOME`または`~/.cache`配下に置き、リポジトリcheckoutと分離する。カタログ表示・import・通常テストでは取得しない。
- 整形作業は一時領域で行い、元ファイルを変更しない。成果物のZIP・展開後サイズ・SHA-256・manifestを確認したら、Git管理領域へコピーしない。Release assetの作成・移行は権利確認とユーザーの明示許可後に行う。
- `datasets.cache_info()`と`datasets.clear_cache()`で、既定キャッシュの容量確認と登録済みデータの削除・再取得を利用できる。容量の見積もりは取得前に示す。

## 4. 候補精査の段階

### Phase A：候補台帳と証拠の整理

対象：`registry/candidates_50_unreviewed.json`

- 各候補に、正式名称、提供者、固定バージョン、公式配布URL、アーカイブSHA-256、形式、件数を記録する。
- ライセンス表記のURLと、元画像の権利・収集元・個別条件を分けて記録する。
- `rights_status`、`technical_status`、`publication_status`を混同しない状態遷移にする。
- 取得可能だが権利不明の候補は、技術検査だけ行い、教材提供は保留する。
- 50件の候補情報を「調査済み」と「承認済み」に読み替えない。

受入条件：候補ごとに、次に確認すべき証拠と保留理由が機械可読になっていること。

### Phase B：優先候補の権利・実体調査

次の調査順は固定リストにせず、台帳に残る未解決事項を基に選ぶ。優先度は、(1)ライセンス・元画像権利が確認可能、(2)固定版と取得条件がある、(3)高校生が扱える問いにできる、(4)既存形式アダプタで使える、の順に評価する。確認済み候補の再監査は、情報更新や保留理由を解消する具体的な根拠がある場合だけ行う。

各候補で次を確認する。

- 公式ページと固定版の一致
- ライセンス本文、出典表示、改変、商用利用、再配布条件
- 元画像の作成者・収集元・第三者データの混在
- 個人情報・不適切画像・医療的誤解・文化的配慮のリスク
- 教材での取得方式、キャッシュ方式、外部配布の可否
- 実データの全量または明示した範囲の検査結果

受入条件：権利状態が`approved_for_classroom`またはそれに相当する明示的な判定にならない候補は、正式提供一覧へ追加しない。

効率化のため、Phase Bは全候補の全量取得から始めない。一次情報と授業価値で短い候補リストを作り、ライセンス・取得の固定条件で足切りした後に、必要な範囲だけ実体を取得する。権利が解決しない場合は変換用の大容量ダウンロードを行わず、source manifestと机上調査で終える。

### Phase C：データ形式別の共通基盤

データ形式を一つに押し込めず、タスクごとに共通APIを作る。

#### 画像分類

- フォルダ分類、CSVラベル、IDXなどを共通の分類アダプタへ変換する。
- `image_path`、`label`、`label_ja`、`label_id`、`split`、`sample_id`、`group_id`を標準列にする。
- 公式testを保持し、公式valがなければtrainだけを再現可能に分割する。
- `to_df()`と`to_torch_dataset()`で同じ標準化済みレコードを使う。

#### 物体検出

- YOLO、COCO、Pascal VOCを、画像ID・ラベル・座標・画像サイズの共通表現へ変換する。
- 座標の原点、単位、画像サイズ、境界外座標を明示する。
- 変換前後の件数・座標・画像対応を検査する。

#### 領域分割

- 元画像とマスクの対応、クラスID、背景、画像サイズを検査する。
- パレット値やマスクの欠損を推測で補わない。

#### LoRA学習素材

- 画像とキャプションを管理し、分類ラベルへ変換しない。
- 基盤モデル、トリガーワード、推奨設定、ライセンス、再配布条件を別管理する。
- `festival_icons`は学習素材。権利条件が確定するまで、取得・検査可能でも教材配布承認済みにはしない。

#### 学習済みLoRA重み

- 学習素材の画像APIと別のカタログ・取得APIにする。
- 公式または作者が指定した固定配布元から取得し、モデルID、版、基盤モデル、SHA-256、利用条件、トリガー語、取得サイズを表示する。
- 明示的な`get`呼び出しでのみ取得し、外部キャッシュへ保存する。重みをPyPI、Git、`CV_data_artifacts`へ入れない。
- 取得・利用条件が許諾されているモデルだけを学生向け一覧に載せる。

受入条件：同じタスク内で、候補ごとの元形式を利用者が意識せず共通操作できること。ただし、未承認候補はAPIに公開しない。

### Phase D：取得・キャッシュ・品質保証

- 固定URL、固定版、既知SHA-256を必須にする。
- SHA-256検証前の展開を禁止する。
- ZIPパス逸脱、シンボリックリンク、展開サイズ超過を拒否する。
- 元データと標準化済みキャッシュを分離し、キャッシュはリポジトリ外に置く。
- Release assetまたは固定公式URLから、利用者が明示取得したデータだけを保存する。カタログ参照ではネットワークアクセスしない。
- 不完全ダウンロード、再試行、オフライン時のエラーを検査する。
- 画像破損、完全一致重複、類似画像候補、ラベル不一致、分割間重複をレポートする。
- 類似画像候補はレビュー用に記録し、自動削除・自動ラベル変更をしない。
- 同一個体・撮影系列・原画像のグループ情報がない場合は、漏洩防止を保証しない。

品質レポートには、画像数、使用可能数、クラス数、分割数、破損数、重複候補、除外理由、分割方法、seed、漏洩リスク、検証日時を含める。

### Phase E：課題選択用のデータ・LoRAライブラリ

Notebookを先にデータごとに固定せず、生徒が課題に合う素材を選べる情報と操作を先に完成させる。

#### データカタログ

- タスク、入力、出力、画像の内容、クラス数、サイズ、推奨環境、学習時間の目安を表示する。
- `student_enabled`、`teacher_preview`、`hold`を一覧上で区別する。
- 課題の種類から候補を絞れるようにするが、曖昧な推測でデータを選ばない。
- 実画像のサンプル、ラベル、日本語説明、出典、ライセンス、制約を同じ画面で確認できるようにする。
- 取得前に権利状態とダウンロードサイズを表示する。

想定API：

```python
from cvlesson import datasets

datasets.list_available(task="classification", audience="student")
datasets.get("トマトの葉")
data.show_examples(9)
data.to_df()
data.to_torch_dataset(split="train", image_size=(64, 64))
```

#### LoRAカタログ

画像分類データとLoRA素材を同じ分類ラベルへ変換しない。LoRAは専用の管理APIを用意する。

```python
from cvlesson import loras

loras.list_available(audience="student")
loras.info("festival_icon_style")
loras.get("festival_icon_style")
```

LoRAごとに、画像・キャプション・トリガーワード・基盤モデル互換性・推奨設定・ライセンス・再配布可否・GPU検証状態を管理する。モデル重みは無断再配布しない。

受入条件：生徒が「分類」「検出」「領域分割」「画像生成・LoRA」のどれを作りたいか選ぶと、利用可能な候補と課題上の制約を確認できること。未承認素材は生徒向け一覧に出さないこと。

### Phase F：CV教材Notebookの新設

LLM講座のNotebookを改修せず、CV用に別ディレクトリと別ファイル名で作成する。referenceの「タイプを選ぶ」「準備」「見本」「自分の課題」「テスト」「開発ログ」「振り返り」という流れをより忠実に参考にし、内容だけを画像・データ・LoRAの課題へ置き換える。

候補構成：

- `notebooks/cv/classification_v1.ipynb`
- `notebooks/cv/detection_v1.ipynb`
- `notebooks/cv/segmentation_v1.ipynb`
- `notebooks/cv/lora_materials_v1.ipynb`（権利承認後のみ）

各Notebookの条件：

- 生徒が最初に「画像を分類する」「画像の中の位置を調べる」「画像の範囲を分ける」「画像生成の絵柄を揃える」などの課題タイプを選べる。
- 課題タイプを選ぶと、利用可能なデータ・LoRAをカタログから選べる。
- 生徒が最初にデータの出典・利用条件・制約を確認できる。
- 実際の画像例とキャプションを確認してから、入力・期待する出力を書く。
- `cvlesson`の実装済みAPIだけを使う。
- データ取得、内容確認、学習または推論、評価、結果の記録を行う。
- 画像分類・検出・分割・LoRA素材を用途混同しない。
- Level 1相当の説明にとどめ、発展機能を持ち込まない。
- 生徒の課題を過度に決めつけず、記入欄と検証手順を用意する。
- 無料Google ColabのCPUを基本とし、GPUが必要な場合は明示する。

受入条件：Notebook単体で、承認済みデータの取得から課題に対応する最小の実行・評価まで再現でき、未実装APIや未承認データを使用可能と書いていないこと。

### Phase G：テスト・公開準備

- 通常テストはネットワーク不要で実行する。
- 実データ全量監査、GPU検証、大容量取得は手動または限定テストへ分離する。
- Python 3.10以降でパッケージビルドを確認する。
- README、データ別説明、AI改造ガイド、NotebookのAPI使用例を一致させる。
- PyPI本番公開、データ用GitHub Release作成、配布先変更、mainへのマージは明示許可まで行わない。

## 5. 段階的な完成目標

### M1：データ・LoRA選択基盤（基盤実装済み）

- 既存のトマトの葉で共通分類APIを安定化する。
- 課題接続が弱いデータを生徒向けAPIから取り下げる。Kuzushiji-MNISTは固定配布物とSHA-256が確定するまで保留する。
- LoRA素材のメタデータ管理APIを作り、権利未確認の素材を生徒向け一覧から除外する。
- 課題タイプから候補を選べるカタログ表示を実装する。

### M2：分類データとLoRAの教材基盤（データ公開条件の解決待ち）

- 権利・実体・品質レポートが揃った分類データを1〜2件追加する。
- 承認済みのLoRA素材がある場合、画像・キャプション・利用例を追加する。
- reference形式のCV分類・画像生成Notebookを作成する。
- クラス不均衡、公式split、グループ漏洩の制約を教材に明記する。

### M3：検出・分割（API・オフライン検証済み、実モデル環境の確認待ち）

- DETR ResNet-50でCOCO 80カテゴリの物体検出推論を提供する。
- SAM ViT-Bで点・矩形入力によるプロンプト式マスク推論を提供し、DETRの枠を渡す連携を用意する。
- 座標・マスクの変換テストを行う。意味領域分割とインスタンス用のプロンプトマスクを混同しない。

### M4：学習済みLoRA重み（4件を登録・固定取得済み、4件目標）

- `fluent_emoji_3d`と`watercolor_sdxl`を登録し、固定revision・SHA-256・利用条件・SDXL互換性を管理する。
- `pixel_art_sdxl`と`thomas_cole_landscape`を追加し、固定revision・Hub公開SHA-256・利用条件・学習元データの記載状況・高校生向け用途を管理する。
- `generation.load()`の明示利用時に配布元から取得し、ハッシュ照合後に適用する。重みはGit/PyPI/CV_data_artifactsへ複製しない。
- 目標4件を登録済み。Hubの固定revision metadataにあるファイルSHA-256を登録し、ライブラリは取得後にSHA-256を検証する。

## 6. 次に実施する課題

### 2026-11-13 LoRAカタログを4件目標に整える

対象仕様：4.4、5.1、5.2、7。登録済み2件の方針を維持し、あと最大2件を目標に一次情報で生徒の課題適性とモデルライセンスを確認する。LoRAの重みと学習データの権利情報は分けて記録する。

順序：
1. SDXL対応候補の公式モデルカードで、用途・ライセンス・固定revision・配布ファイルを確認する。
2. 高校生の身近な困りごとに使える具体的用途を定め、既存2件との用途重複も見る。
3. ライセンス表記、モデルカード、学習元データの記載状況を確認し、不明点を正確に注記する。ライセンスの明示がない候補は採用しない。
4. 条件を満たす候補のみ、完全なrevisionと実ファイルSHA-256を取得・検証して登録する。重みはリポジトリやReleaseへ保存しない。
5. カタログ、使い方、権利・用途説明、ネットワーク不要テストを更新し、Colab実行手順へ進む。

受け入れ条件：採用した各モデルに用途・出典・ライセンス表示・revision・SHA-256・基盤モデル互換性・学習元データの確認状態がある。最大4件とし、条件を満たす候補が不足する場合は実数を明記する。

進捗：4件目標を達成。pixel-artとThomas Cole風の2件を固定revision・Hub公開SHA-256で登録しました。ライセンスと用途を確認し、モデル重みは取得・再配布していません。Python 3.11〜3.13で67テスト成功（各7件skip）、差分の空白検査も成功しました。実モデル取得・生成は未検証です。

### 2026-11-13 Colab実モデル確認Notebook（今回の作業単位）

対象仕様：4.2、4.3、4.4、5.1、5.2、7。仕様0.7に従い、利用者がColabで推論を試せるNotebookを3本用意する。PyTorch/TransformersのDETR・SAM検証、別ランタイムのPaddleOCR検証、SDXLと登録済みLoRA検証を分離する。画像生成の試験にはNotebook内で作る合成風景を使い、利用者の写真送信やデータartifact取得を要求しない。LoRA一覧のライセンスと学習データの注記をモデル取得前に表示する。

順序：
1. SAMの現行Transformers公式手順と照合し、マスク後処理に`original_sizes`と`reshaped_input_sizes`の両方を渡すようAPIとfake backendテストを修正する。
2. そのコードをPRへpushし、CI成功を確認する。その固定commit SHAをNotebookのインストール元に記録する。
3. `notebooks/colab/vision_smoke_test.ipynb`を作成する。T4確認、固定commitの`vision` extra導入、合成画像でのDETR/SAM推論、結果型・マスク形状・GPU利用を表示する。
4. `notebooks/colab/ocr_smoke_test.ipynb`を別に作成する。CPUランタイム、PaddlePaddle公式導入、固定commitの`ocr` extra、合成テキスト画像の推論結果を確認する。
5. `notebooks/colab/generation_smoke_test.ipynb`を作成する。T4確認、固定commitの`diffusion` extra導入、SDXL＋登録済み4 LoRAのtext-to-image / image-to-image推論を行う。入力画像はNotebook内のPillow図形で合成し、LoRAは1件ずつ読み込んでGPUメモリを解放する。
6. Notebook JSON、コードセル構文、Markdown/リンク、固定SHA、公開可能な出力未格納をローカルで確認する。Colab実行前のNotebookを実環境検証済みと記載しない。
7. README、インストール手順、画像生成ガイド、進捗、PR本文を更新し、ユーザーが実行するセル順と成功条件を案内する。

受け入れ条件：3 NotebookがColabで開ける有効な`.ipynb`で、パッケージコード取得は完全な固定commit SHAを使う。画像生成Notebookにはブランチ上の直接起動リンクと簡潔な実行手順があり、4件すべて成功しない場合は失敗を明示する。GPU NotebookはT4がない場合にその旨を明確に表示して終了し、OCR Notebookは別ランタイムを案内する。テスト画像はNotebook内で生成し、モデル・データのバイナリや実行結果をリポジトリへ同梱しない。LoRAの権利と学習データの確認状態を重み取得前に表示し、各推論結果と環境情報を利用者が判定できる。

進捗：DETR/SAM用のT4 Notebook、OCR用のCPU Notebook、LoRAを含むSDXL生成Notebookを作成しました。Notebook JSON・Pythonセル構文・未実行出力を確認済みです。Colabでモデルを実行する前の状態を明記し、実環境の取得・生成は未確認です。

### 2026-11-13 OCRバックエンド実装（この作業単位）

対象仕様：4.2 OCR、5.1 依存関係、5.2 バックエンド連携。日本語PP-OCRv5 mobileのCPU推論APIを追加し、固定revisionからの明示取得、共通結果型、GPU事前確認、任意依存の案内を実装する。

順序：
1. 仕様書へOCRモデル・固定revision・出力・依存境界を記録する（完了）。
2. OCR moduleと遅延import、モデル取得・CPU/GPU指定、入出力変換を実装する。
3. モデル実取得なしのfake backend単体テストとoptional importテストを追加する。
4. READMEと導入説明を更新し、OCR用のPaddlePaddle公式導入分岐と実環境未検証範囲を明記する。
5. 標準ライブラリの全テスト、wheel構築、diff/パッケージメタデータ確認を行う。

進捗：OCR API、固定revision取得、共通結果型、CPU既定/GPU事前確認、インストール・生徒向け説明、mock単体テストを実装しました。Python 3.11/3.12/3.13で全58テスト成功（各7件は未導入の任意依存によるskip）。クリーンwheelを構築し、一時targetへインストールして、データ一覧・軽量import・画像等のバイナリ非同梱を確認しました。モデル実取得、Paddle CPU/GPU推論、Colab T4は未検証です。

受け入れ条件：`import cvlesson`はOCR・Paddle・Hugging Faceを読み込まない。`ocr.load()`はCPU既定で固定モデルを指定し、GPU未対応を推論前に明確に拒否する。`reader.predict()`は文字、信頼度、四点座標を共通型で返す。モデル取得・GPU・実OCR精度は通常テストで実行せず、別途実環境検証待ちとして記録する。

### 2026-11-13 検出・領域分割の推論API（コード実装・オフライン確認済み、実モデル確認待ち）

対象仕様：4.3、5.1、5.2、7。仕様0.6で採用モデル、固定revision、ライセンス表記、サイズ、タスク範囲、利用者指定モデルの固定revision条件を先に確定した。DETRはApache-2.0表示・約167 MB、SAMはTransformersが選ぶsafetensors重み約375 MB（Hub上の全ファイル表示は約1.13 GB）。DETRはCOCO 80カテゴリの閉集合検出、SAMはラベルなしの点/矩形プロンプトマスクであり、意味領域分割モデルではない。

順序：
1. 仕様へモデルと入出力契約を追加（完了）。
2. `vision` extraと遅延importの推論APIを実装する。CPUを既定にし、GPUは明示指定と事前検査を行う。
3. DETRのラベル・信頼度・画像座標xyxy、SAMの二値マスク・品質スコアを共通型へ正規化する。DETR枠からSAMを呼ぶ補助APIを実装する。別モデル指定はrepository IDと完全な40桁revisionを必須にする。
4. ダウンロードを伴わないfake backendテストを追加し、任意依存の遅延読み込みと不正な座標・装置指定を確認する。
5. 日本語README、インストール手順、AI改造ガイドとvision専用ガイドを更新し、各モデルの固定版・権利・容量・限界を明記する。
6. ネットワーク不要テスト、wheel、クリーン環境importを確認して進捗を記録する。実モデルCPU/GPU推論とColab T4は未確認として区別する。

受け入れ条件：`import cvlesson`でtorch/transformers/huggingface_hubを読み込まない。モデル読み込みを明示した時だけ固定revisionの重みを取得する。CPUが既定で、指定GPUの利用不可は重み取得前にエラーにする。既定モデル以外はrepository IDと完全な40桁revisionを必須にし、浮動参照を拒否する。検出結果はCOCO英語ラベル・0〜1スコア・元画像座標のxyxyを返す。SAM結果は元画像寸法の二値マスクとスコアを返し、検出との連携でラベルをSAMの意味ラベルのように扱わない。実際のモデル出力とColab T4は別途検証待ちとする。

進捗：`vision` API、固定revision、利用者指定モデル、遅延依存、CPU既定/GPU明示選択、座標入力検証、結果型、検出枠からSAMへの連携、初心者向け説明を実装しました。SAMの最新Transformers手順に合わせて、マスク後処理へ原画像サイズ・変換後サイズを渡します。Python 3.11/3.12/3.13で全66テスト成功（各7件skip）。Python 3.11でwheelを構築・一時領域へインストールし、基本importがtorch/Transformers/Hub/NumPy/Pillowを読み込まず、wheelにモデル・画像バイナリがないことを確認しました。Colab用Notebook 2本を作り、JSONとコードセル構文を確認しました。実モデル取得・推論とColab T4は未確認です。

### OCR以降の残作業

1. [データ優先候補の確認表](data-first-shortlist-2026-11-09.md)に挙げた既存準備物の権利・内容上の残件を解消する。まず再処理不要の候補を選び、根拠に食い違いがある場合は台帳・レポートを揃えてから進める。
2. Release assetがない準備済みデータは、元ZIPと成果物の固定SHA-256、manifest、帰属表示、変更説明を照合し、権利上の保留が解消した後にのみRelease/APIへ進める。
3. 既存監査済み候補を追加した後、一次情報で固定版・ライセンス・内容の見込みを短く確認し、最低15件、目標20件に向けて追加する。残り候補は無差別に全量取得せず、優先順位を付ける。
4. LoRAは目標4件の固定取得APIを実装済み。実モデル取得・生成はColabで確認する。
5. 生徒向けAPIは22件になりました。追加データのライセンス・固定取得・用途説明を整えたため、データ選定を完了とする。その後、全API・README・データ別説明・AI改造ガイドを揃えてPyPI公開候補を仕上げる。PyPI本番公開とデータReleaseは明示許可の境界に従う。

技術的に取得できることだけでは教材公開の承認とみなさず、準備済み・権利確認済み・公開済みを別に記録する。

### 2026-11-11 追加審査：Road Traversing Knowledge

- CC BY 4.0の固定v1、配布ZIPサイズ・SHA-256を公式Mendeley APIで確認。全1,402 PNGをデコードし、701画像・701マスクの352×288同名対応、train 561 / validation 140の公式分割を確認しました。
- マスクは13クラスIDの多クラス方式です。既存の二値マスク処理と混同しないよう、クラスID保持型のPyTorch Dataset対応を追加しています。
- 画像12枚を代表目視。道路環境の課題には使えますが、ブラジルの道路画像であり日本の道路安全を判定する用途には使いません。第三者コンテンツが含まれる場合の権利は全画像で個別確認していません。
- 整形済みZIPはCV_data_artifactsの固定Release assetに置き、Git/PyPIには画像・マスクを追加しません。Release v0.1.0を公開してassetのサイズ・SHAを再検証済み。API登録PRは提出準備中です。

### 2コマ演習対応の現在地（2026-12-16追記）

コード候補 `bd2ee48d6e7e754330f4bb6aa807ecf88759ef13` で EXIF 共通処理、LoRA 依存事前検査、lesson APIを実装し、標準155テスト成功。残りは同SHAを参照する教材試作の実行確認、CPU/T4での実モデル確認、実行時間測定、ワークシートとの対応確認。公開版の同番号と候補は混同しない。
