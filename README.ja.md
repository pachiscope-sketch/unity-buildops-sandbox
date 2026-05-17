# unity-buildops-sandbox

`unity-buildops-sandbox` は、Unity開発チーム向けのCI/CD、ビルド自動化、リリース運用改善を示すための架空サンプルリポジトリです。

実案件のコード、実在企業、現職・前職、顧客情報、実ビルドログ、証明書、署名情報、ストア情報、Webhook URL、社内構成情報は含みません。副業案件の相談時に「どういう観点でUnityビルド運用を改善できるか」を説明するためのポートフォリオ用デモです。

## このリポジトリについて

Unity本体が入っていない環境でも確認できるように、実ビルドではなく mock build を使っています。

- Jenkinsfile は Unity CI/CD の流れを示します。
- GitHub Actions は push / pull_request で mock CI を実行します。
- Pythonスクリプトで Unity ビルドログを解析します。
- Slack通知は dry-run がデフォルトで、secrets を出力しない作りです。
- Addressables、リリース前チェック、トラブルシューティングの運用ドキュメントも含めています。

## 想定課題

### 手動ビルドが属人化している

担当者のローカルPCだけでビルドできる状態だと、休暇・退職・端末不調のたびにリリースリスクが上がります。CIで再現できる手順に落とすことで、誰が実行しても同じ結果に近づけます。

### Android/iOSビルドエラーの原因調査に時間がかかる

Gradle、Xcode署名、Provisioning Profile、Unityバージョン差分など、Unityスマホゲームのビルド失敗は原因が散らばりがちです。このサンプルではログ解析で初動を早める考え方を示しています。

### Addressables配信手順が手作業になっている

Addressablesのビルド、成果物確認、Blob/CDN配信用ディレクトリへの配置をCIに寄せることで、手作業ミスや配信漏れを減らします。

### リリース前チェックが人に依存している

ストア提出、署名、バージョン、Remote Config、Addressables、CDN、Slack通知、ロールバックなどをチェックリスト化し、確認漏れを防ぎます。

### ビルド失敗の通知・初動が遅い

Slack通知とログ分類を組み合わせることで、「失敗した」だけでなく「何を最初に見るべきか」まで共有できます。

## このサンプルで示していること

### Jenkins Pipeline設計

パラメータ検証、mock build、ログ解析、成果物保管、Slack通知までを Declarative Pipeline として整理しています。

### Unityビルド自動化の基本構成

`Assets/Editor/BuildScript.cs` に Android / iOS / Windows 向けの `BuildPipeline.BuildPlayer` 構成例を置いています。商用プロジェクトで必要になる署名、証明書、出力先、Scripting Define Symbols の扱いもコメントで補足しています。

### Addressablesビルドの分離

`Assets/Editor/AddressablesBuildScript.cs` で、アプリ本体ビルドと Addressables ビルドを分けて扱う構成を示しています。

### Slack通知

`ci/scripts/notify_slack.py` は dry-run がデフォルトです。実送信する場合のみ Jenkins credentials や GitHub Secrets から Webhook URL を渡す想定です。

### ビルドログ解析

`ci/scripts/parse_unity_build_log.py` は以下の分類を行います。

- Android Gradleエラー
- iOS署名エラー
- Addressablesビルドエラー
- Unity License Serverエラー
- 不明なエラー
- 成功

### リリースチェックリスト

`docs/release-checklist-ja.md` に、Unityスマホゲームのリリース前確認観点をまとめています。

## ローカルでの実行方法

```bash
cd unity-buildops-sandbox
python --version
python -m pip install -r requirements.txt
python -m pytest tests
python ci/scripts/parse_unity_build_log.py ci/sample-logs/success.log
python ci/scripts/parse_unity_build_log.py ci/sample-logs/android-gradle-error.log
bash ci/scripts/mock_unity_build.sh Android Development success
bash ci/scripts/mock_unity_build.sh Android Development android_gradle_error
```

最後のコマンドは失敗ビルドの疑似実行なので、非ゼロ終了になります。

## 発注者向けに提供できる支援例

- Unityビルドエラー調査
- Jenkins導入・改善
- iOS/Android署名・リリース前チェック
- Addressables配信設計
- Slack通知・障害検知フロー整備
- Windows / macOS ビルドマシンの構築・保守
- Git LFSを含むUnityリポジトリ運用改善
- Unity Accelerator / Unity License Server を想定したビルド環境改善

## 注意事項

- このリポジトリは架空サンプルです。
- 実案件コードではありません。
- 実ビルドログ、実証明書、実Webhook URL、実ストア情報は含みません。
- secrets は絶対にコミットしないでください。
- 公開前に `.gitignore` と差分を確認し、署名ファイルや接続文字列が含まれていないことを確認してください。
