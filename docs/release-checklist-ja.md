# Unityスマホゲーム リリース前チェックリスト

このチェックリストは架空サンプルです。実案件の内部手順やストア情報は含みません。各プロジェクトの運用ルールに合わせて調整してください。

## Android

- Bundle Identifier / Application ID がリリース用になっている。
- Version Name / Version Code がリリース計画と一致している。
- AAB / APK の出力形式が提出先に合っている。
- Min SDK / Target SDK がストア要件を満たしている。
- Keystore、alias、署名パスワードはCI credentialsから参照している。
- Proguard / R8 / IL2CPP 設定がリリース用になっている。
- Google Play Console提出前の内部テストビルドで起動確認済み。

## iOS

- Bundle Identifier がリリース用になっている。
- Build Number / Marketing Version がリリース計画と一致している。
- Team ID、Provisioning Profile、Certificate がCI credentialsから参照されている。
- Xcode version と Unity iOS module の組み合わせを確認済み。
- `xcodebuild archive` と `exportArchive` のログを保存している。
- App Store Connect提出前にTestFlight用ビルドで起動確認済み。

## Addressables

- Addressables groups の変更差分を確認した。
- Remote Build Path / Remote Load Path が対象環境に合っている。
- Catalog、hash、bundleの出力先を確認した。
- Content Update の必要有無を確認した。
- 古いカタログへのロールバック手順を確認した。
- アプリ本体バージョンとAddressablesカタログの対応を記録した。

## CDN/Blob配信

- 配信先コンテナやディレクトリが対象環境に合っている。
- CDN endpoint とキャッシュ設定を確認した。
- アップロード後のファイル数、サイズ、hashを確認した。
- CDN purge / warmup の必要有無を確認した。
- 本番反映前にStaging配信でロード確認した。
- ロールバック先のカタログとbundleが残っている。

## Jenkins/CI

- Jenkinsfile の対象branch条件を確認した。
- `PLATFORM`、`BUILD_PROFILE`、`BUILD_ADDRESSABLES` の値を確認した。
- Unity version、Android SDK/NDK/JDK、Xcode version を確認した。
- Git LFS のpullが成功している。
- Unity License Server またはライセンス認証状態を確認した。
- 成果物、Unity Editor log、Gradle log、Xcode log をarchiveしている。

## Slack通知

- 成功通知と失敗通知の送信先チャンネルを確認した。
- Slack Webhook URL はcredentialsから参照している。
- 通知にビルド番号、対象platform、profile、失敗カテゴリが含まれる。
- secretsや証明書情報が通知本文に出ない。
- 失敗時の初動担当者や確認手順が分かる。

## ロールバック

- 直前の安定版アプリビルドを特定できる。
- Addressablesカタログのロールバック先を特定できる。
- CDN cacheの戻し方を確認した。
- ストア提出後に問題が出た場合の停止・差し戻し判断者を確認した。
- 監視項目と初動連絡先を確認した。

## ストア提出前確認

- スクリーンショット、説明文、年齢レーティング、プライバシー情報を確認した。
- SDK、広告、Analytics、課金、Push通知の設定を確認した。
- メンテナンス告知やリリースノートの準備ができている。
- QA承認、PM承認、開発責任者承認の状態を確認した。
- 提出ビルドとリリースノートのバージョンが一致している。

## セキュリティ

- secrets、Webhook URL、証明書、keystore、接続文字列をコミットしていない。
- CIログにパスワードやtokenが出力されていない。
- `.gitignore` が署名ファイルと秘密情報を除外している。
- 公開リポジトリに実案件名、顧客名、内部URLが含まれていない。
- リリース権限を持つCI credentialsの管理者と更新手順を確認した。
