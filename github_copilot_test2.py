
import asyncio
from copilot import CopilotClient
from copilot.session import PermissionHandler


async def main():

    client = CopilotClient()
    session = None

    try:
        print("Copilotに接続します")

        await client.start()

        print("Copilot接続完了")

        # セッション作成
            #model="gpt-5",
        session = await client.create_session(
            on_permission_request=PermissionHandler.approve_all,
            model="auto",
            streaming=False
        )

        print("セッション作成完了")

        # イベント監視
        def on_event(event):
            print("イベント:", event.type)

            if "error" in str(event.type).lower():
                print("エラー詳細:", event.data)

        session.on(on_event)

        # 質問
        #日本の建設工事における足場の安全基準について
        #説明してください。
        #prompt = """
        #日本の原燃における日本原燃の工事・品質・放射線管理基準を元にした
        #KYTについて説明してください。
        #"""
        #六ケ所村のMOX処理工場の工事現場で「足場の設置」、「型枠作成」の作業があります。注意ポイントを教えて下さい。
        #あなたは日本原燃の施工管理者です。六ケ所村のMOX処理工場の工事現場で「MOX燃料の取り出し」の作業があります。注意ポイントを教えて下さい。
        #あなたは日本原燃の施工管理者です。六ケ所村のMOX処理工場の工事現場での注意事項を列記して下さい。
        #あなたは日本原燃の施工管理者です。六ケ所村のMOX処理工場の工事現場での注意事項を要約列記して下さい。今日は、１２月１８日足場作りの作業です。
        #あなたは日本原燃の施工管理者です。六ケ所村MOX処理工場の工事現場での注意事項を要約列記して下さい。今日は、１２月１８日 鉄筋地組の作業です。
        #あなたは日本原燃の施工管理者です。六ケ所村MOX処理工場の工事現場での注意事項を要約列記して下さい。今日は、12月18日 MOX燃料移動の作業です。
        prompt = """
        あなたは日本原燃の施工管理者です。六ケ所村MOX処理工場の工事現場での安全管理上の注意事項を要約列記して下さい。
        今日は、12月18日 鉄筋地組の作業です。
        """

        print("Copilotに質問を送信します")

        response = await session.send_and_wait(
            prompt,
            timeout=120.0
        )

        if response:
            print("\n【Copilotの回答】")
            print(response.data.content)
        else:
            print("回答が取得できませんでした")

    except TimeoutError:
        print("エラー: Copilotがタイムアウトしました")

    except Exception as e:
        print("エラーが発生しました")
        print(type(e).__name__)
        print(str(e))

    finally:
        if session is not None:
            await session.disconnect()

        await client.stop()

        print("Copilot終了")


if __name__ == "__main__":
    asyncio.run(main())
    