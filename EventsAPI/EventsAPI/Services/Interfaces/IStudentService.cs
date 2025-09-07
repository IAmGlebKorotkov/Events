using EventsAPI.DTOs.Events;

namespace EventsAPI.Services.Interfaces
{
    public interface IStudentService
    {
        Task<List<EventDto>> GetAllEventsAsync(string studentEmail);
        Task RegisterForEventAsync(Guid eventId, string studentEmail);
        Task CancelRegistrationAsync(Guid eventId, string studentEmail);
        Task<List<EventDto>> GetRegisteredEventsAsync(string studentEmail);
        Task<List<EventDto>> GetAvailableEventsAsync(string studentEmail);
    }
}