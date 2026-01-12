import { useAuth } from '../context/AuthContext';

export function Navbar() {
    const { user, logout } = useAuth();

    return (
        <header className="bg-black text-white font-sans">
            {/* Top Bar for Utility Links (Desktop only usually) */}
            <div className="bg-black border-b border-gray-900 hidden md:block">
                <div className="max-w-7xl mx-auto px-8 py-1 flex justify-end space-x-6 text-[10px] uppercase tracking-widest font-bold text-gray-400">
                    <span className="hover:text-white cursor-pointer transition-colors">Students</span>
                    <span className="hover:text-white cursor-pointer transition-colors">Faculty & Staff</span>
                    <span className="hover:text-white cursor-pointer transition-colors">Alumni</span>
                </div>
            </div>

            <div className="max-w-7xl mx-auto px-4 sm:px-8 h-20 flex justify-between items-center">
                {/* Official Stacked Logo Construction */}
                <div className="flex items-center space-x-3 group cursor-pointer">
                    <div className="flex flex-col items-end leading-none">
                        <span className="text-[13px] font-medium tracking-wider text-white">CAL STATE</span>
                        <span className="text-[22px] font-extrabold tracking-tight text-white mt-[-2px]">EAST BAY</span>
                    </div>
                    {/* Red diamond accent often seen in the logo */}
                    <div className="h-2 w-2 bg-csueb-red transform rotate-45 mt-2 group-hover:animate-pulse"></div>
                </div>

                {/* Navigation Links */}
                <nav className="hidden md:flex items-center space-x-8">
                    {['MYCSUEB', 'DIRECTORY', 'LIBRARY', 'CANVAS'].map((item) => (
                        <a key={item} href="#" className="text-sm font-bold text-white hover:text-csueb-red transition-colors relative group py-2">
                            {item}
                            <span className="absolute bottom-0 left-0 w-0 h-0.5 bg-csueb-red transition-all duration-300 group-hover:w-full"></span>
                        </a>
                    ))}
                </nav>

                {/* User Actions & Menu */}
                <div className="flex items-center space-x-6">
                    <div className="hidden lg:flex flex-col items-end mr-2">
                        <span className="text-xs font-bold text-white">{user?.email}</span>
                        <span className="text-[10px] text-csueb-red uppercase tracking-widest">{user?.role}</span>
                    </div>

                    <button
                        onClick={logout}
                        className="text-xs font-bold uppercase tracking-widest text-white border border-white/30 px-4 py-2 hover:bg-white hover:text-black transition-all"
                    >
                        Sign Out
                    </button>

                    {/* Hamburger Menu Box (Black on Yellow/Gold is common, but referencing image it's Gold button) */}
                    <button className="bg-[#D4AF37] text-black px-4 py-2 font-bold uppercase tracking-wider text-sm hover:bg-yellow-500 transition-colors flex items-center space-x-2">
                        <span>MENU</span>
                        <div className="flex flex-col space-y-[3px]">
                            <span className="w-4 h-0.5 bg-black"></span>
                            <span className="w-4 h-0.5 bg-black"></span>
                            <span className="w-4 h-0.5 bg-black"></span>
                        </div>
                    </button>
                </div>
            </div>
        </header>
    );
}
