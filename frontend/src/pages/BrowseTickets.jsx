import { useEffect, useState } from "react";
import { Search, MapPin, Calendar, Ticket, IndianRupee } from "lucide-react";
import toast from "react-hot-toast";
import api from "../api";

export default function BrowseTickets() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);

  // Filters
  const [movie, setMovie] = useState("");
  const [theatre, setTheatre] = useState("");
  const [maxPrice, setMaxPrice] = useState("");

  // Pagination
  const limit = 12;
  const [offset, setOffset] = useState(0);

  const fetchTickets = async (currentOffset = offset) => {
    setLoading(true);
    try {
      const params = { limit, offset: currentOffset };
      if (movie.trim()) params.movie = movie.trim();
      if (theatre.trim()) params.theatre = theatre.trim();
      if (maxPrice) params.max_price = Number(maxPrice);

      const res = await api.get("/tickets/", { params });
      setTickets(res.data || []);
    } catch (err) {
      console.error(err);
      toast.error("Failed to load tickets");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTickets(offset);
  }, [offset]);

  const handleSearch = (e) => {
    e.preventDefault();
    setOffset(0);
    fetchTickets(0);
  };

  const handleClear = () => {
    setMovie("");
    setTheatre("");
    setMaxPrice("");
    setOffset(0);
    // Reset params manually for immediate fetch
    api
      .get("/tickets/", { params: { limit, offset: 0 } })
      .then((res) => setTickets(res.data || []))
      .catch(() => toast.error("Failed to load tickets"));
  };

  const formatDate = (isoString) => {
    if (!isoString) return "";
    return new Date(isoString).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Available Tickets</h1>
        <p className="text-sm text-slate-500 mt-1">
          Browse verified resale movie tickets protected by escrow.
        </p>
      </div>

      {/* Search & Filter Bar */}
      <form
        onSubmit={handleSearch}
        className="bg-white p-4 rounded-xl shadow-sm border border-slate-200 mb-8 grid grid-cols-1 md:grid-cols-4 gap-3"
      >
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Search movie..."
            value={movie}
            onChange={(e) => setMovie(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div className="relative">
          <MapPin className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Theatre name..."
            value={theatre}
            onChange={(e) => setTheatre(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div className="relative">
          <IndianRupee className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="number"
            min="1"
            placeholder="Max price..."
            value={maxPrice}
            onChange={(e) => setMaxPrice(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div className="flex gap-2">
          <button
            type="submit"
            className="flex-1 bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium py-2 rounded-lg transition cursor-pointer"
          >
            Search
          </button>
          <button
            type="button"
            onClick={handleClear}
            className="px-3 py-2 border border-slate-300 text-slate-600 hover:bg-slate-100 text-sm rounded-lg transition cursor-pointer"
          >
            Clear
          </button>
        </div>
      </form>

      {/* Ticket Grid */}
      {loading ? (
        <div className="text-center py-12 text-slate-500">Loading tickets...</div>
      ) : tickets.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-slate-200">
          <Ticket className="w-10 h-10 text-slate-300 mx-auto mb-3" />
          <p className="text-slate-600 font-medium">No matching tickets found</p>
          <p className="text-xs text-slate-400 mt-1">
            Try clearing filters or join the Waitlist to get instant alerts!
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {tickets.map((ticket) => (
            <div
              key={ticket.id}
              className="bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition p-5 flex flex-col justify-between"
            >
              <div>
                <div className="flex justify-between items-start gap-2 mb-3">
                  <h2 className="text-lg font-bold text-slate-900">
                    {ticket.movie_name}
                  </h2>
                  <span className="bg-indigo-50 text-indigo-700 font-bold text-sm px-2.5 py-1 rounded-md">
                    ₹{ticket.price}
                  </span>
                </div>

                <div className="space-y-2 text-sm text-slate-600">
                  <p className="flex items-center gap-2">
                    <MapPin className="w-4 h-4 text-slate-400 shrink-0" />
                    <span>{ticket.theatre_name}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Calendar className="w-4 h-4 text-slate-400 shrink-0" />
                    <span>{formatDate(ticket.show_time)}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Ticket className="w-4 h-4 text-slate-400 shrink-0" />
                    <span>
                      Seats: <strong className="text-slate-800">{ticket.seat_numbers}</strong>
                    </span>
                  </p>
                </div>
              </div>

              <div className="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between">
                <span className="text-xs font-medium text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded">
                  {ticket.status || "AVAILABLE"}
                </span>
                <button
                  onClick={() => toast.success(`Escrow buy flow coming soon for #${ticket.id}`)}
                  className="bg-slate-900 hover:bg-indigo-600 text-white text-xs font-medium px-4 py-2 rounded-lg transition cursor-pointer"
                >
                  Buy Ticket
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      <div className="mt-8 flex justify-between items-center">
        <button
          disabled={offset === 0}
          onClick={() => setOffset((prev) => Math.max(0, prev - limit))}
          className="px-4 py-2 text-sm border border-slate-300 rounded-lg bg-white hover:bg-slate-100 disabled:opacity-40 cursor-pointer"
        >
          Previous
        </button>
        <span className="text-xs text-slate-500">
          Page {Math.floor(offset / limit) + 1}
        </span>
        <button
          disabled={tickets.length < limit}
          onClick={() => setOffset((prev) => prev + limit)}
          className="px-4 py-2 text-sm border border-slate-300 rounded-lg bg-white hover:bg-slate-100 disabled:opacity-40 cursor-pointer"
        >
          Next
        </button>
      </div>
    </div>
  );
}