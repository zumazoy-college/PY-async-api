import asyncio
import aiohttp
import json
from datetime import datetime

API_KEY = "BDRZGyTHqUZKjZeFSEvAOA==p6du8TWNcx7zwCEY"
BASE_URL = "https://api.api-ninjas.com/v1"

async def validate_phone(session, phone, country):
    try:
        async with session.get(f"{BASE_URL}/validatephone?number={phone}&country={country}",
                               headers={"X-Api-Key": API_KEY}) as response:
            if response.status == 200:
                return await response.json()
            return {"is_valid": False}
    except Exception:
        return {"is_valid": False}

async def validate_email(session, email):
    try:
        async with session.get(f"{BASE_URL}/validateemail?email={email}",
                               headers={"X-Api-Key": API_KEY}) as response:
            if response.status == 200:
                return await response.json()
            return {"is_valid": False}
    except Exception:
        return {"is_valid": False}

async def validate_contact(session, contact, results):
    phone_result = await validate_phone(session, contact['phone'], contact.get('country'))
    email_result = await validate_email(session, contact['email'])

    result = {
        **contact,
        "phone_validation": phone_result,
        "email_validation": email_result,
        "is_valid": phone_result.get('is_valid', False) and email_result.get('is_valid', False),
        "timestamp": datetime.now().isoformat()
    }

    results.append(result)
    return result

def save_to_json(results, filename="contacts_validation.json"):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\nРезультаты сохранены в {filename}")
    except Exception as e:
        print(f"\nОшибка сохранения: {e}")

def input_with_default(prompt, default):
    user_input = input(f"{prompt} [{default}]: ").strip()
    return user_input if user_input else default


async def main():
    print("=== Валидатор контактных данных ===")

    async with aiohttp.ClientSession() as session:
        use_default = input("Использовать тестовые данные? (y/n): ").lower() == 'y'

        results = []
        if use_default:
            contacts = [
                {"name": "Иван Петров", "phone": "+79161234567", "email": "ivan@mail.ru", "country": "RU"},
                {"name": "John Smith", "phone": "12345", "email": "invalid-email", "country": "US"}
            ]
        else:
            contacts = []
            print("\nВведите данные контактов (оставьте пустым для значений по умолчанию):")
            while True:
                print(f"\nКонтакт #{len(contacts) + 1}")
                contacts.append({
                    "name": input_with_default("Имя", "Иван Иванов"),
                    "phone": input_with_default("Телефон", "+79161234567"),
                    "country": input_with_default("Код страны (например RU, US, GB)", "RU"),
                    "email": input_with_default("Email", "example@gmail.com")
                })
                if input("Добавить еще один контакт? (y/n): ").lower() != 'y':
                    break

        print("\nПроверяем контакты...")
        await asyncio.gather(*[validate_contact(session, c, results) for c in contacts])

        print("\nРезультаты проверки:")
        for result in results:
            status = "✓ ВАЛИДЕН" if result['is_valid'] else "✗ НЕВАЛИДЕН"
            print(f"\n{result['name']} - {status}")

            phone = result['phone_validation']
            country = result.get('country', '')
            print(f"Телефон ({country}): {result['phone']} {'✓' if phone['is_valid']
            else '✗ - Неправильный номер телефона для '}{'' if phone['is_valid'] else country}")

            email = result['email_validation']
            print(f"Email: {result['email']} {'✓' if email['is_valid'] else '✗ - Неверный формат email!'}")

        if input("\nСохранить результаты в JSON? (y/n): ").lower() == 'y':
            save_to_json(results)


if __name__ == "__main__":
    asyncio.run(main())
