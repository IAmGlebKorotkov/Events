using EventsAPI.DTOs.Auth;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using System.Security.Claims;
using EventsAPI.Services;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize]
    public class UsersController : ControllerBase
    {
        private readonly IUserService _userService;
        private readonly IRoleService _roleService;
        private readonly IEventService _eventService;

        public UsersController(IUserService userService, IRoleService roleService, IEventService eventService)
        {
            _userService = userService;
            _roleService = roleService;
            _eventService = eventService;
        }

        [HttpGet("pending")]
        public async Task<IActionResult> GetPendingUsers()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                var users = await _userService.GetPendingUsersAsync();
                return Ok(users);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
        
        [HttpGet("events/all-with-participants")]
        [Authorize] // Добавляет замочек в Swagger
        public async Task<IActionResult> GetAllEventsWithParticipants(
            [FromQuery] int pageNumber = 1, 
            [FromQuery] int pageSize = 10)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                var result = await _eventService.GetAllEventsWithParticipantsForDeaneryAsync(pageNumber, pageSize);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet]
        public async Task<IActionResult> GetAllUsers()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                var users = await _userService.GetAllUsersAsync();
                return Ok(users);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("{userId}/approve")]
        public async Task<IActionResult> ApproveUser(Guid userId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                await _userService.ApproveUserAsync(userId);
                return Ok(new { message = "Пользователь подтвержден" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("{userId}/reject")]
        public async Task<IActionResult> RejectUser(Guid userId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                await _userService.RejectUserAsync(userId);
                return Ok(new { message = "Пользователь отклонен" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        private string GetEmailFromToken()
        {
            return User.FindFirstValue("email")
                   ?? User.FindFirst(ClaimTypes.Email)?.Value
                   ?? User.FindFirst("http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress")?.Value;
        }
    }
}