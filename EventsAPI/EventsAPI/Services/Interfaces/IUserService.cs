using EventsAPI.DTOs.Auth;

namespace EventsAPI.Services.Interfaces
{
    public interface IUserService
    {
        Task<List<UserDto>> GetPendingUsersAsync();
        Task<List<UserDto>> GetAllUsersAsync();
        Task ApproveUserAsync(Guid userId);
        Task RejectUserAsync(Guid userId);
    }
}