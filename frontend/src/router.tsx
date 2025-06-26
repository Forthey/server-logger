import { createBrowserRouter } from "react-router-dom";

import Error from "./components/Error"
import Auth from "./components/Auth/Auth"
import App from "./components/App/App";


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
        }
    ]
}]);


export default router;
