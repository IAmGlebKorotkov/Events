using EventsAPI.DTOs.Auth;

namespace EventsAPI.Services.Interfaces
{
    public interface IAuthService
    {
        Task<LoginResponseDto> LoginAsync(LoginDto loginDto);
        Task<LoginResponseDto> RegisterAsync(RegisterDto registerDto);
        Task<LoginResponseDto> UpdateProfileAsync(string email, UpdateProfileDto updateProfileDto); // Изменили int на string
        Task<UserDto> GetProfileAsync(string email); 
    }
}