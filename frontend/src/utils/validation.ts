import { validate as validateEmail } from 'email-validator';


function length_validator(value: string): string | null {
    if (value.length < 8 || value.length > 255) {
        return "Неверная длинна поля";
    }

    return null;
}


function is_space(value: string): string | null {
    if (value.includes(" ")) {
        return "Поле содержит пробелы";
    }
    
    return null;
}


function empty(value: string): string | null {
    if (value === "") {
        return "Поле пустое";
    }
    
    return null;
}


function base_validation(value: string): string | null {
    const empty_verdict = empty(value);

    if (empty_verdict !== null) {
        return empty_verdict;
    }

    return is_space(value);
}


export function validate_email(email: string): string | null {
    const verdict = base_validation(email);

    if (verdict !== null) {
        return verdict;
    }

    if (email === "root" || validateEmail(email)) {
        return null;
    };

    return "Неверный формат почты";
}


export function validate_password(password: string): string | null {
    const verdict = base_validation(password);

    if (verdict !== null) {
        return verdict;
    }
    
    return length_validator(password);
}
