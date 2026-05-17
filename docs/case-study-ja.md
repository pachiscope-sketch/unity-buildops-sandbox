# ケーススタディ: Unityビルド運用改善デモ

この文書は、LinkedInや副業プロフィールで説明しやすい形に整理した架空のケーススタディです。実案件の成果、実在企業の情報、顧客情報、実ビルドログ、証明書、Webhook URL、社内構成情報は含みません。

## 背景

Unityスマートフォンゲーム開発では、Android / iOS / Windows のビルド、Addressables配信、署名、リリース前チェック、CI通知など、多くの作業がリリース直前に集中します。

手順が人に依存していると、担当者不在時のビルド停止、署名ミス、Addressables配信漏れ、Slack通知の遅れなどが起きやすくなります。

## 課題

- 手動ビルドが属人化し、再現性が低い。
- Android GradleエラーやiOS署名エラーの切り分けに時間がかかる。
- Addressablesのビルドと配信準備が手作業になっている。
- リリース前チェックが個人の記憶や経験に依存している。
- ビルド失敗時のSlack通知が遅く、初動が曖昧になる。

## 設計方針

- Unity本体がない環境でも検証できるよう mock build を用意する。
- Jenkins Pipeline の各ステージを読みやすく分離する。
- ビルド失敗後もログ解析と成果物保管を実行する。
- Slack通知はログ分類結果から生成する。
- secrets、証明書、署名情報、Webhook URLは環境変数やCI credentialsから渡す。
- リリース前チェックと障害対応手順をドキュメント化する。

## 実装内容

- `Jenkinsfile` に Declarative Pipeline のサンプルを作成。
- `mock_unity_build.sh` / `mock_unity_build.ps1` でUnityビルドを疑似実行。
- `parse_unity_build_log.py` で Android Gradle、iOS署名、Addressables、Unity License Server のエラーを分類。
- `notify_slack.py` でSlack通知payloadを生成。デフォルトはdry-run。
- `BuildScript.cs` に Android / iOS / Windows のUnityビルドエントリポイント例を作成。
- `AddressablesBuildScript.cs` にAddressablesビルドとCDN配信準備の考え方を記載。
- リリースチェックリスト、トラブルシューティングガイド、Mermaid図を追加。

## 期待される効果

- ビルド手順の再現性が上がる。
- エラー調査の初動が速くなる。
- リリース前確認の抜け漏れを減らせる。
- Addressables配信の作業ミスを減らせる。
- CI失敗時に、Slack上で次に見るべき箇所が分かる。
- 新しい開発メンバーにもビルド運用の全体像を共有しやすい。

## 発注者向けに提供できること

- Unityビルドエラーのスポット調査。
- Jenkins Pipeline の導入、整理、改善。
- iOS / Android 署名まわりのCI化支援。
- AddressablesビルドとCDN配信設計の見直し。
- Slack通知、ログ解析、障害検知フローの整備。
- リリース前チェックリストの作成。
- Windows / macOS ビルドマシンの環境差分調査。

このデモは架空サンプルですが、設計観点は実務でそのまま応用しやすいように整理しています。
