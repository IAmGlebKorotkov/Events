namespace EventsAPI.Services.Interfaces
{
    public interface IRoleService
    {
        Task<bool> IsUserDeanery(string email);
        Task<bool> IsUserManager(string email);
        Task<bool> IsUserStudent(string email);
        Task<bool> IsUserApproved(string email);
        Task<string> GetUserRole(string email);
    }
}