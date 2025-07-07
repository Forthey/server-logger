import IUser from "../../../models/User";
import AuthService from "../../../services/AuthService";
import "./UserComponent.css";


interface Prop {
    id:     number
    user:   IUser

    refresh: () => void
}


function UserComponent({ id, user, refresh }: Prop) {
    function disable() {
        if (id === user.id) {
            return;
        }

        AuthService.change_status(user.id).then(() => {
            refresh();
        })
        .catch((exception) => {
            console.log(exception);
        });
    }

    return (
        <div className="user-component">
            <p>ID: { user.id }</p>
            <p>Email: { user.email }</p>
            <p>Status: { user.is_superuser ? "Супер-админ" : "Администратор" }</p>
            <p>Active: { user.is_active ? "Активен" : "Не активен" }</p>
            
            <button onClick={ disable } disabled={ id === user.id } className={ user.is_active ? "disabled" : "enable" }>
                { user.is_active ? "Деактивировать" : "Активировать" }
            </button>
        </div>
    );
}


export default UserComponent;
