import { useState } from "react";

import { AxiosError } from "axios";

import { validate_email, validate_password } from "../../../utils/validation";
import ValidField from "../../ValidField/ValidFiled";
import InputData from "../../ValidField/InputData";
import AuthService from "../../../services/AuthService";
import Arrow from "../../icons/Arrow";
import "./UserForm.css";


interface Prop {
    setAdding:  (value: boolean) => void

    refresh:    () => void
}


function UserForm({ setAdding, refresh }: Prop) {
    const [emailData, setEmail]         = useState<InputData>({ content: "", isValid: false });
    const [passwordData, setPassword]   = useState<InputData>({ content: "", isValid: false });

    const [isLoading, setLoading]       = useState<boolean>(false);
    const [error, setError]             = useState<string | null>(null);

    function clearFields() {
        setEmail({ content: "", isValid: false });
        setPassword({ content: "", isValid: false });
    }

    function sendRegRequest() {
        setLoading(true);

        AuthService.register(emailData.content, passwordData.content).then(() => {
            setLoading(false);
            setAdding(false);
            refresh();
        })
        .catch((exception) => {
            if (!(exception instanceof AxiosError)) {
                console.log(exception);
                setError("Неизвестная ошибка");
            }

            setError(exception.response.data.detail);
        })
        .finally(() => {
            clearFields();
            setLoading(false);
        });
    }

    return (
        <>
        { isLoading &&
            <div className="loading">
                <div className="loader"></div>
            </div>
        }

        <div id="register-form" className={isLoading ? "blur" : ""}>
            <button onClick={ () => setAdding(false) }>
                <Arrow/>
            </button>

            <h2>Форма регистрации</h2>

            <div>
                <ValidField
                    type="email"
                    placeholder="email"
                    content={ { value: emailData, setValue: setEmail } }
                    validFunction={ validate_email }
                />

                <ValidField
                    type="password"
                    placeholder="password"
                    content={ { value: passwordData, setValue: setPassword } }
                    validFunction={ validate_password }
                />
            </div>

            <p>{ error }</p>

            <button onClick={sendRegRequest}>Зарегистрировать</button>
        </div>
        </>
    );
}


export default UserForm;
