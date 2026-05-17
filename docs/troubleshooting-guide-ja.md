# Unityビルド失敗時のトラブルシューティングガイド

このガイドは架空サンプルです。実案件の内部URL、証明書名、顧客情報、実ログは含みません。

## まず確認すること

- 失敗したplatformとbuild profile。
- Unity version、agent OS、Android SDK/NDK/JDK、Xcode version。
- 直近の変更差分。
- Git LFSの取得状況。
- Unity Editor log、Gradle log、Xcode log の有無。
- `parse_unity_build_log.py` の分類結果。

## Android Gradleエラー

よくある原因:

- Android SDK / NDK / JDK version の不一致。
- Gradle dependency の解決失敗。
- Android resource linking failed。
- plugin version とUnity versionの相性。
- keystore設定や署名設定の不足。

初動:

- `Execution failed for task` の直後を確認する。
- `launcher` / `unityLibrary` どちらのmoduleで失敗しているか見る。
- CI agentのAndroid SDK pathを確認する。
- ローカル再現時は同じUnity versionとJDKを使う。
- 依存関係更新直後ならGradle cacheの影響も疑う。

## iOS署名エラー

よくある原因:

- Certificateがagentに入っていない。
- Provisioning ProfileがBundle Identifierと一致していない。
- Team IDが違う。
- `exportOptions.plist` のmethodが提出用途と合っていない。
- Xcode version差分で署名挙動が変わった。

初動:

- `xcodebuild archive` と `exportArchive` のどちらで失敗したか確認する。
- `No profiles for ... were found` のBundle Identifierを確認する。
- CI credentialsからprofileとcertificateが正しく展開されているか確認する。
- keychain unlockとcodesign identity一覧を確認する。

## Addressablesビルドエラー

よくある原因:

- Addressables group内の参照切れ。
- Remote Build Path / Remote Load Path の設定ミス。
- Content state fileの不足。
- bundle出力先の権限不足。
- catalog更新とアプリバージョンの整合性不足。

初動:

- `AddressableAssetSettings.BuildPlayerContent` 付近のログを確認する。
- group schemaとprofile variableを確認する。
- Staging / Production でremote pathが混ざっていないか確認する。
- 生成物のcatalog、hash、bundle数を確認する。

## Unity License Serverエラー

よくある原因:

- License Serverに到達できない。
- agentのライセンス認証が切れている。
- Unity versionとライセンス構成が合っていない。
- ネットワークやプロキシ設定の変更。

初動:

- `LICENSE SYSTEM` のログを確認する。
- agentからLicense Serverへ疎通できるか確認する。
- 同じagent上でUnityをbatchmode起動できるか確認する。
- 複数agentで同時に起きている場合はネットワーク側を優先して見る。

## Git LFS起因の不足ファイル

よくある原因:

- CI checkout後に `git lfs pull` が走っていない。
- LFS quotaや認証が切れている。
- `.gitattributes` の設定漏れ。
- 大きなassetがpointer fileのままになっている。

初動:

- 失敗箇所がmissing texture、missing prefab、import errorか確認する。
- LFS pointer fileが残っていないか確認する。
- CI checkout stepのLFS設定を確認する。
- clone権限とLFS権限が同じか確認する。

## ネットワーク/CDN起因の問題

よくある原因:

- Blob Storageへのアップロード失敗。
- CDN purgeが完了していない。
- StagingとProductionのendpoint取り違え。
- cache TTLにより古いcatalogが残っている。
- agentから外部サービスへの通信制限。

初動:

- アップロード対象ファイル数とhashを確認する。
- CDN URLからcatalogとbundleを直接取得できるか確認する。
- purge / warmup の結果を確認する。
- アプリが参照しているremote load pathを確認する。

## Jenkins Agentの環境差分

よくある原因:

- agentごとにUnity versionが違う。
- Android SDK / JDK / Xcode versionが違う。
- PATHや環境変数が違う。
- キャッシュや一時ディレクトリの状態が違う。
- macOS keychain設定が違う。

初動:

- 成功agentと失敗agentのツールversionを比較する。
- Unity、Android、Xcode、Python、Git LFSのversionをログに出す。
- agent labelと実行ノードを確認する。
- キャッシュ削除で再現性が変わるか確認する。

## 再発防止

- よくある失敗はログ parser に分類ルールを追加する。
- 失敗カテゴリごとのRunbookをSlack通知から参照できるようにする。
- release checklistに確認項目を追加する。
- agent環境をコード化または構成管理する。
- 成功ログと失敗ログを比較しやすい形でarchiveする。
