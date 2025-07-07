import { createBrowserRouter } from "react-router-dom";

import Admin from "./components/Admin/Admin";
import Auth from "./components/Auth/Auth"
import App from "./components/App/App";
import Error from "./components/Error";


const router = createBrowserRouter([{
    path: "/",
    errorElement: <Error/>,
    children: [
        {
            path: '',
            element: <App/>,
        },
        {
            path: "auth",
            element: <Auth/>
        },
        {
            path: "admin",
            element: <Admin/>
        },
    ]
}]);


export default router;
