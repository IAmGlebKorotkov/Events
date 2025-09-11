using EventsAPI.DTOs.Events;

namespace EventsAPI.Services.Interfaces
{
    public interface IEventService
    {
        Task<EventDto> CreateEventAsync(CreateEventDto createEventDto, string managerEmail);
        Task<List<EventDetailDto>> GetCompanyEventsAsync(string managerEmail);
        Task<EventDetailDto> GetEventAsync(Guid eventId, string userEmail);
        Task UpdateEventAsync(Guid eventId, UpdateEventDto updateEventDto, string managerEmail);
        Task DeleteEventAsync(Guid eventId, string managerEmail);
        Task<PaginatedEventsResponse> GetAllEventsWithParticipantsForDeaneryAsync(int pageNumber, int pageSize);
    }
}