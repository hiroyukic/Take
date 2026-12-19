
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
        prompt = """
        日本の原燃における日本原燃の工事・品質・放射線管理基準を元にした
        KYTについて説明してください。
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
    